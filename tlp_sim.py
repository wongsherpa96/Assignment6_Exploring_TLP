import m5
from m5.objects import *
import argparse
import os
parser = argparse.ArgumentParser()
parser.add_argument('--threads', type=int, default=1)
parser.add_argument('--opLat', type=int, default=6)
parser.add_argument('--issueLat', type=int, default=1)
args = parser.parse_args()
if args.opLat + args.issueLat != 7:
    parser.error('Latency values must add up to 7')
class L1Cache(Cache):
    size = '32KiB'
    assoc = 2
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 20
system = System()
system.clk_domain = SrcClockDomain()
system.clk_domain.clock = '1GHz'
system.clk_domain.voltage_domain = VoltageDomain()
system.mem_mode = 'timing'
system.mem_ranges = [AddrRange('512MiB')]
system.cpu = [X86MinorCPU(cpu_id=i) for i in range(args.threads)]
system.membus = SystemXBar()
for cpu in system.cpu:
    for fu in cpu.executeFuncUnits.funcUnits:
        if isinstance(fu, MinorDefaultFloatSimdFU):
            fu.opLat = args.opLat
            fu.issueLat = args.issueLat
    cpu.icache = L1Cache()
    cpu.dcache = L1Cache()
    cpu.icache_port = cpu.icache.cpu_side
    cpu.dcache_port = cpu.dcache.cpu_side
    cpu.icache.mem_side = system.membus.cpu_side_ports
    cpu.dcache.mem_side = system.membus.cpu_side_ports
    cpu.createInterruptController()
    cpu.interrupts[0].pio = system.membus.mem_side_ports
    cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
    cpu.interrupts[0].int_responder = system.membus.mem_side_ports
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports
system.system_port = system.membus.cpu_side_ports
binary = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daxpy')
system.workload = SEWorkload.init_compatible(binary)
process = Process()
process.cmd = [binary, str(args.threads)]
for cpu in system.cpu:
    cpu.workload = process
    cpu.createThreads()
root = Root(full_system=False, system=system)
m5.instantiate()
print('Starting DAXPY simulation')
print('Threads:', args.threads)
print('Operation latency:', args.opLat)
print('Issue latency:', args.issueLat)
exit_event = m5.simulate()
print('Simulation completed')
print('Exit tick:', m5.curTick())
print('Exit cause:', exit_event.getCause())
