#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")" && pwd)
cd "${GEM5_HOME:-$HOME/gem5}"
for op in 1 2 3 4 5 6; do
    issue=$((7-op))
    for threads in 1 2 4 8; do
        out="m5out_tlp_${op}_${issue}_t${threads}"
        mkdir -p "$out"
        echo "Running: opLat=$op issueLat=$issue threads=$threads"
        if build/X86/gem5.opt --outdir="$out" "$project/tlp_sim.py" --threads="$threads" --opLat="$op" --issueLat="$issue" > "$out/run.log" 2>&1 && grep -Fq 'Checksum: 400000.00' "$out/run.log" && grep -Fq 'exiting with last active thread context' "$out/run.log"; then
            echo "SUCCESS: $out"
        else
            echo "FAILED: $out; check $out/run.log"
            exit 1
        fi
    done
done
echo 'All 24 experiments completed successfully.'
