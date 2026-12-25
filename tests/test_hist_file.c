/* Test V6 hist_file (B): dem tu file theo khoi phai khop tung bin voi hist_seq. Chay: make test */
#include "dataset.h"
#include "hist.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TMP "test_hist_file_tmp.bin"

static int fail = 0;
#define CHECK(cond, msg) do { \
    if (cond) printf("  [OK]   %s\n", msg); \
    else { printf("  [FAIL] %s\n", msg); fail = 1; } \
} while (0)

/* n khong chia het cho block, block = 1 phan tu, block > n, block = n */
static void test_match(void) {
    const size_t N = 10007;
    const int BINS[] = { 1, 7, 256, 70001 };
    const size_t BLOCKS[] = { 1, 100, 4096, 10007, 1 << 20 };
    for (int d = 0; d < DIST_COUNT; d++) {
        dataset_t ds;
        int ok = dataset_generate(&ds, (dist_t)d, N, 1) == 0 &&
                 dataset_save(TMP, &ds, (dist_t)d, 1) == 0;
        for (size_t i = 0; ok && i < sizeof BINS / sizeof BINS[0]; i++) {
            size_t bytes = (size_t)BINS[i] * sizeof(uint64_t), n = 0;
            uint64_t *want = malloc(bytes), *got = malloc(bytes);
            hist_seq(ds.x, N, BINS[i], want, NULL);
            for (size_t j = 0; j < sizeof BLOCKS / sizeof BLOCKS[0]; j++) {
                memset(got, 0xFF, bytes);
                if (hist_file(TMP, BINS[i], BLOCKS[j], got, &n, NULL) != 0 || n != N ||
                    memcmp(want, got, bytes) != 0) {
                    printf("  sai: %s bins=%d block=%zu\n", dist_name((dist_t)d), BINS[i], BLOCKS[j]);
                    ok = 0;
                }
            }
            free(want);
            free(got);
        }
        char msg[96];
        snprintf(msg, sizeof msg, "%s: khop hist_seq voi moi bins, block", dist_name((dist_t)d));
        CHECK(ok, msg);
        dataset_free(&ds);
    }
}

static void test_errors(void) {
    uint64_t h[4] = { 9, 9, 9, 9 };
    size_t n = 99;
    dataset_t empty = { 0 };
    CHECK(dataset_save(TMP, &empty, DIST_UNIFORM, 1) == 0 && hist_file(TMP, 4, 16, h, &n, NULL) == 0 &&
          n == 0 && h[0] + h[1] + h[2] + h[3] == 0, "n = 0: histogram toan 0");

    /* header khai 100 phan tu nhung file bi cat con 50 */
    float x[100] = { 0 };
    dataset_t ds = { .n = 100, .x = x };
    unsigned char raw[DATASET_HEADER_SIZE + 200];
    int ok = dataset_save(TMP, &ds, DIST_UNIFORM, 1) == 0;
    FILE *f = fopen(TMP, "rb");
    ok = ok && f && fread(raw, 1, sizeof raw, f) == sizeof raw;
    if (f) fclose(f);
    f = fopen(TMP, "wb");
    ok = ok && f && fwrite(raw, 1, sizeof raw, f) == sizeof raw;
    if (f) fclose(f);
    h[0] = 9;
    CHECK(ok && hist_file(TMP, 4, 16, h, NULL, NULL) == -1 && h[0] == 9,
          "file bi cat: tra ve -1, khong ghi out");

    remove(TMP);
    CHECK(hist_file(TMP, 4, 16, h, NULL, NULL) == -1, "file khong ton tai: tra ve -1");
}

int main(void) {
    test_match();
    test_errors();
    return fail;
}
