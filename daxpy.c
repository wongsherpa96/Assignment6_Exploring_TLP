#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#define N 100000
double x[N], y[N];
double a = 2.0;
int nthreads = 1;
void *daxpy(void *arg) {
    int id = *(int *)arg;
    int start = id * N / nthreads;
    int end = (id + 1) * N / nthreads;
    for (int i = start; i < end; i++) y[i] = a * x[i] + y[i];
    return NULL;
}
int main(int argc, char *argv[]) {
    if (argc > 1) nthreads = atoi(argv[1]);
    if (nthreads < 1 || nthreads > 8) return 1;
    pthread_t threads[8];
    int ids[8];
    for (int i = 0; i < N; i++) { x[i] = 1.0; y[i] = 2.0; }
    for (int i = 1; i < nthreads; i++) {
        ids[i] = i;
        if (pthread_create(&threads[i], NULL, daxpy, &ids[i]) != 0) return 1;
    }
    ids[0] = 0;
    daxpy(&ids[0]);
    for (int i = 1; i < nthreads; i++) pthread_join(threads[i], NULL);
    double sum = 0.0;
    for (int i = 0; i < N; i++) sum += y[i];
    printf("Threads: %d\n", nthreads);
    printf("DAXPY completed successfully\n");
    printf("Checksum: %.2f\n", sum);
    return 0;
}
