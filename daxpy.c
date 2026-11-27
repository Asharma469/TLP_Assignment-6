#include <stdio.h>
#include <stdlib.h>
#include <omp.h>

#define VECTOR_SIZE 65536

void daxpy_kernel(double a, double *x, double *y, int n, int num_threads) {
    omp_set_num_threads(num_threads);

    #pragma omp parallel for schedule(static)
    for (int i = 0; i < n; i++) {
        y[i] = a * x[i] + y[i];
    }
}

int main(int argc, char **argv) {
    int num_threads = (argc > 1) ? atoi(argv[1]) : 2;
    int iterations  = (argc > 2) ? atoi(argv[2]) : 100;
    double a = 2.5;

    double *x = (double *)malloc(VECTOR_SIZE * sizeof(double));
    double *y = (double *)malloc(VECTOR_SIZE * sizeof(double));

    for (int i = 0; i < VECTOR_SIZE; i++) {
        x[i] = (double)(i % 100) * 0.1;
        y[i] = (double)(i % 50) * 0.5;
    }

    printf("[Daxpy TLP] Size: %d, Threads: %d, Iterations: %d\n", VECTOR_SIZE, num_threads, iterations);

    for (int it = 0; it < iterations; it++) {
        daxpy_kernel(a, x, y, VECTOR_SIZE, num_threads);
    }

    printf("[Daxpy TLP] Finished. Result y[0]: %f\n", y[0]);

    free(x);
    free(y);
    return 0;
}