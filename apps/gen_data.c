/* gen_data - sinh file du lieu cho thi nghiem (Thanh vien A).
 *
 *   gen_data <phan_phoi> <n> <seed> <file.bin>     vd: gen_data zipf1.5 1e8 1 ~/data/zipf15_1e8.bin
 *   gen_data big <phan_phoi> <n> <seed> <file.bin>  nhu tren nhung sinh tung khoi 5e7 phan tu:
 *                                                   dung khi n lon hon RAM
 *   gen_data image <rong> <cao> <seed> <file.pgm>  vd: gen_data image 4096 4096 1 ~/data/img4096.pgm
 *
 * phan_phoi: uniform normal zipf1.1 zipf1.5 onebin sorted. n nhan ca dang 1e6, 1e8.
 * File lon de ngoai repo (vd ~/data), khong commit. */
#include "dataset.h"

#include <errno.h>
#include <math.h>
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void usage(void) {
    fprintf(stderr,
            "Cach dung:\n"
            "  gen_data <phan_phoi> <n> <seed> <file.bin>\n"
            "  gen_data big <phan_phoi> <n> <seed> <file.bin>\n"
            "  gen_data image <rong> <cao> <seed> <file.pgm>\n"
            "phan_phoi:");
    for (int d = 0; d < DIST_COUNT; d++) fprintf(stderr, " %s", dist_name((dist_t)d));
    fprintf(stderr, "\n");
}

/* So nguyen khong am, nhan ca dang khoa hoc (1e8). Tra ve -1 neu khong hop le. */
static int parse_count(const char *s, uint64_t *out) {
    char *end;
    errno = 0;
    double v = strtod(s, &end);
    if (errno || *end != '\0' || v < 0 || v > 1e12 || v != floor(v)) return -1;
    *out = (uint64_t)v;
    return 0;
}

static int run_image(char **argv) {
    uint64_t w, h, seed;
    if (parse_count(argv[2], &w) || parse_count(argv[3], &h) || parse_count(argv[4], &seed) ||
        w == 0 || h == 0 || w > 65536 || h > 65536) {
        usage();
        return 2;
    }
    dataset_t ds;
    double t0 = omp_get_wtime();
    if (dataset_generate_image(&ds, (int)w, (int)h, seed) != 0) {
        fprintf(stderr, "Loi: khong du bo nho cho anh %llux%llu\n",
                (unsigned long long)w, (unsigned long long)h);
        return 1;
    }
    double t1 = omp_get_wtime();
    if (pgm_save(argv[5], ds.px, ds.w, ds.h) != 0) {
        fprintf(stderr, "Loi: khong ghi duoc %s\n", argv[5]);
        dataset_free(&ds);
        return 1;
    }
    double t2 = omp_get_wtime();
    printf("image %dx%d seed=%llu -> %s (sinh %.2f s, ghi %.2f s)\n", ds.w, ds.h,
           (unsigned long long)seed, argv[5], t1 - t0, t2 - t1);
    dataset_free(&ds);
    return 0;
}

/* Sinh file lon hon RAM: khoi j dung seed + j, ghi noi tiep. Khoi dau ghi bang dataset_save,
 * sau do sua n trong header (offset 8, uint64; dataset_save da bao dam may little-endian).
 * Voi n <= BIG_BLOCK thi giong het gen_data thuong. "sorted" chi tang dan trong tung khoi. */
#define BIG_BLOCK 50000000u
static int run_big(char **argv) {
    int d = dist_from_name(argv[2]);
    uint64_t n, seed;
    if (d < 0 || parse_count(argv[3], &n) || parse_count(argv[4], &seed) || n == 0) {
        usage();
        return 2;
    }
    double t0 = omp_get_wtime();
    FILE *f = NULL;
    int ok = 1;
    for (uint64_t done = 0, j = 0; ok && done < n; j++) {
        dataset_t ds;
        size_t m = (size_t)(n - done < BIG_BLOCK ? n - done : BIG_BLOCK);
        if (dataset_generate(&ds, (dist_t)d, m, seed + j) != 0) { ok = 0; break; }
        if (j == 0)
            ok = dataset_save(argv[5], &ds, (dist_t)d, seed) == 0 &&
                 (f = fopen(argv[5], "r+b")) != NULL &&
                 fseek(f, 8, SEEK_SET) == 0 && fwrite(&n, sizeof n, 1, f) == 1 &&
                 fseek(f, 0, SEEK_END) == 0;
        else
            ok = fwrite(ds.x, sizeof(float), m, f) == m;
        dataset_free(&ds);
        done += m;
    }
    if (f) ok = (fclose(f) == 0) && ok;
    if (!ok) {
        fprintf(stderr, "Loi: khong ghi duoc %s (thieu bo nho hoac het dia?)\n", argv[5]);
        return 1;
    }
    printf("%s n=%llu seed=%llu -> %s (%.2f s)\n", argv[2], (unsigned long long)n,
           (unsigned long long)seed, argv[5], omp_get_wtime() - t0);
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 6 && strcmp(argv[1], "big") == 0) return run_big(argv);
    if (argc != 5 && !(argc == 6 && strcmp(argv[1], "image") == 0)) {
        usage();
        return 2;
    }
    if (argc == 6) return run_image(argv);

    int d = dist_from_name(argv[1]);
    uint64_t n, seed;
    if (d < 0 || parse_count(argv[2], &n) || parse_count(argv[3], &seed)) {
        usage();
        return 2;
    }

    dataset_t ds;
    double t0 = omp_get_wtime();
    if (dataset_generate(&ds, (dist_t)d, (size_t)n, seed) != 0) {
        fprintf(stderr, "Loi: khong sinh duoc du lieu (thieu bo nho?)\n");
        return 1;
    }
    double t1 = omp_get_wtime();
    if (dataset_save(argv[4], &ds, (dist_t)d, seed) != 0) {
        fprintf(stderr, "Loi: khong ghi duoc %s\n", argv[4]);
        dataset_free(&ds);
        return 1;
    }
    double t2 = omp_get_wtime();

    double sum = 0.0;
    for (size_t i = 0; i < ds.n; i++) sum += ds.x[i];
    printf("%s n=%llu seed=%llu -> %s (sinh %.2f s, ghi %.2f s, trung binh %.4f)\n",
           dist_name((dist_t)d), (unsigned long long)n, (unsigned long long)seed, argv[4],
           t1 - t0, t2 - t1, ds.n ? sum / (double)ds.n : 0.0);
    dataset_free(&ds);
    return 0;
}
