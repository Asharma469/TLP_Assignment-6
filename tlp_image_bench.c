#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <omp.h>

#define WIDTH 128
#define HEIGHT 128
#define SIZE (WIDTH * HEIGHT)
#define ALIGNMENT 32

void process_tlp(float *in, float *out, int iterations, int num_threads);

double get_time_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

int main(int argc, char *argv[]) {
    int num_threads = 2;
    int iterations = 50;

    if (argc > 1) num_threads = atoi(argv[1]);
    if (argc > 2) iterations = atoi(argv[2]);

    float *input = NULL;
    float *output = NULL;

    if (posix_memalign((void **)&input, ALIGNMENT, SIZE * sizeof(float)) != 0 ||
        posix_memalign((void **)&output, ALIGNMENT, SIZE * sizeof(float)) != 0) {
        fprintf(stderr, "Error: Memory allocation failed.\n");
        free(input);
        free(output);
        return 1;
    }

    for (int i = 0; i < SIZE; i++) {
        input[i] = (float)(i % 256) / 255.0f;
        output[i] = 0.0f;
    }

    printf("Starting TLP Image Processing Benchmark: Threads=%d, Iterations=%d, Grid=%dx%d\n",
           num_threads, iterations, WIDTH, HEIGHT);

    double start_time = get_time_sec();
    process_tlp(input, output, iterations, num_threads);
    double elapsed = get_time_sec() - start_time;

    printf("Execution Finished. Elapsed Time: %.6f seconds\n", elapsed);
    printf("Sample Output [0..3]: %.4f, %.4f, %.4f, %.4f\n",
           output[0], output[1], output[2], output[3]);

    free(input);
    free(output);
    return 0;
}

void process_tlp(float *in, float *out, int iterations, int num_threads) {
    omp_set_num_threads(num_threads);

    for (int iter = 0; iter < iterations; iter++) {
        #pragma omp parallel for collapse(1) schedule(static)
        for (int i = 1; i < HEIGHT - 1; i++) {
            for (int j = 1; j < WIDTH - 1; j++) {
                int idx = i * WIDTH + j;

                // Tone mapping curve + 3x3 spatial filter kernel
                float val = in[idx];
                float tone = val / (1.0f + val);    // Simple Reinhard tone mapping
                float blur = (in[idx - WIDTH] + in[idx + WIDTH] +
                              in[idx - 1] + in[idx + 1] + val) * 0.2f;
                out[idx] = tone * 0.5f + blur * 0.5f;
            }
        }
    }
}
