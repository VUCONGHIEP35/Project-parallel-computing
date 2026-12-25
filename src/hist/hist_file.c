/* V6 hist_file - histogram cua file .bin lon hon RAM (B).
 * File duoc chia thanh cac khoi `block` phan tu. Moi thread co vung dem va mang dem rieng, tu doc
 * khoi cua minh roi dem luon; cuoi cung gop T mang mot lan nhu V3b. Doc va dem deu song song.
 * Bo nho: T * block * 4 byte (vung dem) + T * bins * 8 byte (mang dem), khong phu thuoc n.
 * Moi thread mo file rieng nen vi tri doc doc lap, khong can khoa. */
#define _POSIX_C_SOURCE 200809L
#define _FILE_OFFSET_BITS 64
#include "hist.h"
#include "compat.h"
#include "dataset.h"

#include <omp.h>
#include <stdio.h>
#include <string.h>

#ifdef _WIN32
#define SEEK64(f, off) _fseeki64((f), (long long)(off), SEEK_SET)
#else
#include <sys/types.h>
#define SEEK64(f, off) fseeko((f), (off_t)(off), SEEK_SET)
#endif

#define CACHE_LINE 64
#define PER_LINE (CACHE_LINE / sizeof(uint64_t))
#define GAP (256 / sizeof(uint64_t))               /* cach nhau 256 byte nhu V3, xem hist_local.c */

int hist_file(const char *path, int bins, size_t block, uint64_t *out, size_t *n_out, timing_t *tm) {
    if (!path || !out || bins < 1 || block < 1 || block > SIZE_MAX / sizeof(float)) return -1;
    double t0 = omp_get_wtime();

    size_t n;
    FILE *f0 = dataset_open(path, &n);
    if (!f0) return -1;
    fclose(f0);

    const int T = omp_get_max_threads();
    if (block > n) block = n ? n : 1;              /* file nho: khong cap phat thua */
    const long long K = (long long)(n / block + (n % block != 0));
    const size_t stride = ((size_t)bins + PER_LINE - 1) / PER_LINE * PER_LINE + GAP;
    uint64_t *local = xaligned_alloc(CACHE_LINE, (size_t)T * stride * sizeof *local);
    if (!local) return -1;

    int err = 0;
    double sum_init = 0.0, sum_io = 0.0, sum_compute = 0.0;

    #pragma omp parallel num_threads(T) reduction(+:sum_init, sum_io, sum_compute)
    {
        double a = omp_get_wtime();
        /* Xoa ca T mang (khong chi mang cua minh): neu runtime cap it thread hon T, mang thua van la 0 */
        #pragma omp for schedule(static)
        for (int t = 0; t < T; t++)
            memset(local + (size_t)t * stride, 0, stride * sizeof *local);

        uint64_t *h = local + (size_t)omp_get_thread_num() * stride;
        float *buf = xaligned_alloc(CACHE_LINE, block * sizeof *buf);
        size_t n_check;
        FILE *f = dataset_open(path, &n_check);
        if (f) setvbuf(f, NULL, _IONBF, 0);        /* da co buf rieng, khong can dem them cua stdio */
        if (!buf || !f || n_check != n) {
            #pragma omp atomic write
            err = 1;
        }
        sum_init += omp_get_wtime() - a;

        /* dynamic: thread doc xong som thi lay khoi tiep theo */
        #pragma omp for schedule(dynamic, 1)
        for (long long k = 0; k < K; k++) {
            int stop;
            #pragma omp atomic read
            stop = err;
            if (stop || !buf || !f) continue;

            const size_t first = (size_t)k * block;
            const size_t m = n - first < block ? n - first : block;
            double b = omp_get_wtime();
            if (SEEK64(f, DATASET_HEADER_SIZE + (uint64_t)first * sizeof(float)) != 0 ||
                fread(buf, sizeof(float), m, f) != m) {
                #pragma omp atomic write
                err = 1;
                continue;
            }
            double c = omp_get_wtime();
            for (size_t i = 0; i < m; i++)
                h[bin_of(buf[i], bins)]++;
            sum_io += c - b;
            sum_compute += omp_get_wtime() - c;
        }

        if (f) fclose(f);
        xaligned_free(buf);
    }

    double t1 = omp_get_wtime();
    if (!err) {
        #pragma omp parallel for schedule(static) num_threads(T)
        for (int b = 0; b < bins; b++) {
            uint64_t s = 0;
            for (int t = 0; t < T; t++)
                s += local[(size_t)t * stride + b];
            out[b] = s;
        }
    }
    double t2 = omp_get_wtime();
    xaligned_free(local);
    if (err) return -1;

    if (n_out) *n_out = n;
    if (tm) {
        tm->t_io      = sum_io / T;
        tm->t_init    = sum_init / T;
        tm->t_compute = sum_compute / T;
        tm->t_merge   = t2 - t1;
        tm->t_total   = t2 - t0;
    }
    return 0;
}
