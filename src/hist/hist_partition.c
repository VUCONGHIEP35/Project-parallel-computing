/* V5 - histogram chia khoi hai luot (partitioned histogram) (B).
 *
 * Van de: voi B lon (vd 2^20), T mang dem cuc bo cua V3 chiem T*B*8 byte (128 MiB khi T = 16),
 * vuot xa L3 24 MiB -> gan nhu moi lan cong deu truot bo dem.
 *
 * Y tuong: chia B bin thanh K khoi lien tiep, moi khoi BLK = 2^s bin (BLK*8 byte vua L2),
 * don du lieu theo khoi truoc roi moi dem:
 *   1. Dem khoi : moi thread dem so phan tu cua phan du lieu minh roi vao tung khoi -> cnt[t][k].
 *   2. Quet     : tong tien to (exclusive scan) tren cnt theo thu tu (k, t) -> off[t][k] =
 *                 vi tri dau tien thread t ghi phan tu cua khoi k vao mang tam. Cac doan khong
 *                 chong nhau nen buoc 3 khong can dong bo.
 *   3. Phan tan : moi thread chep chi so bin cua tung phan tu vao doan cua khoi tuong ung
 *                 (mot buoc cua radix sort, on dinh).
 *   4. Dem bin  : chia cac khoi cho cac thread (schedule dynamic). Thread nhan khoi k dem doan
 *                 tmp cua khoi k thang vao out[k*BLK .. (k+1)*BLK) -> chi mot thread ghi vung do,
 *                 vung do vua L2, khong can mang cuc bo va khong can gop.
 *
 * Chi phi: doc x hai lan (buoc 1, 3), ghi + doc mang tam n*4 byte (buoc 3, 4), deu tuan tu hoac
 * gan tuan tu; doi lai moi lan cong o buoc 4 trung L2. Bo nho them: n*4 byte (mang tam).
 * Mang tam luu chi so bin (uint32_t) thay vi x de buoc 4 khong phai tinh lai bin_of.
 *
 * Bang cnt chi co T*K o (16 * 64 = 1024 voi B = 2^20, s = 14) nen buoc 2 quet tuan tu: vai micro giay,
 * quet song song (Blelloch) se cham hon vi chi phi dong bo lon hon ca phep tinh.
 *
 * Han che: buoc 4 can bang tai theo khoi. Du lieu lech (onebin, zipf) don gan het vao mot khoi
 * -> mot thread lam gan het buoc 4.
 *
 * Khi B <= 2^16 -> goi V3b: T mang cuc bo con vua L3 (16 * 2^16 * 8 = 8 MiB), hai luot doc them
 * cua V5 la phi. Do thu tren may B (i7-12700H, khong phai may do chinh), N = 10^7, T = 16,
 * uniform: B = 65536 V3b 4,8 ms, V5 16 ms;
 * B = 262144 V3b 19,5 ms, V5 11,1 ms -> diem giao nam giua 2^16 va 2^18.
 *
 * Kich thuoc khoi mac dinh s = 14 (BLK = 16384 bin = 128 KiB): quet s = 11..17 voi B = 2^20
 * thi s = 13..14 nhanh nhat (8,3 ms), s = 15 la 10,6 ms (may B). Nguong va s chon theo may B;
 * may do chinh (Core Ultra 7 155H, L2 lon hon) can xac nhan lai bang E8K.
 *
 * Bien moi truong HIST_PART_SHIFT (tuy chon, 6..24): dat s = log2(BLK) cho thi nghiem E8K va test.
 * Khi co bien nay, nguong goi V3b chi con B <= BLK (khong ap 2^16) de luon chay thuat toan chia khoi. */
#include "hist.h"
#include "compat.h"

#include <omp.h>
#include <stdlib.h>
#include <string.h>

#define CACHE_LINE    64
#define DEFAULT_SHIFT  14
#define FALLBACK_SHIFT 16   /* B <= 2^16 -> V3b (khi khong dat HIST_PART_SHIFT) */

/* Doc HIST_PART_SHIFT mot lan (ham luon duoc goi ngoai vung song song).
 * Tra ve s; *forced = 1 neu bien moi truong hop le. */
static int block_shift(int *forced) {
    static int s = -1, f = 0;
    if (s < 0) {
        const char *e = getenv("HIST_PART_SHIFT");
        int v = e ? atoi(e) : 0;
        f = (v >= 6 && v <= 24);
        s = f ? v : DEFAULT_SHIFT;
    }
    *forced = f;
    return s;
}

void hist_partition(const float *x, size_t n, int bins, uint64_t *out, timing_t *tm) {
    int forced;
    const int s = block_shift(&forced);
    const size_t blk = (size_t)1 << s;
    const size_t fallback = forced || s > FALLBACK_SHIFT ? blk : (size_t)1 << FALLBACK_SHIFT;
    if ((size_t)bins <= fallback) {   /* it bin: V3b nhanh hon (hoac chi co mot khoi) */
        hist_local_parmerge(x, n, bins, out, tm);
        return;
    }

    double t0 = omp_get_wtime();
    const int Tmax = omp_get_max_threads();
    const int K = (int)(((size_t)bins + blk - 1) >> s);
    /* moi hang cnt (mot thread) bat dau o dau cache line: buoc 1 cac thread ghi hang rieng */
    const size_t row = ((size_t)K + 7) / 8 * 8;
    size_t *cnt = xaligned_alloc(CACHE_LINE, (size_t)Tmax * row * sizeof *cnt);
    size_t *start = malloc(((size_t)K + 1) * sizeof *start);   /* doan cua khoi k: [start[k], start[k+1]) */
    uint32_t *tmp = malloc((n ? n : 1) * sizeof *tmp);
    if (!cnt || !start || !tmp) abort();
    double t1 = omp_get_wtime();

    #pragma omp parallel num_threads(Tmax)
    {
        const int T = omp_get_num_threads();   /* runtime co the cap it hon Tmax */
        const int t = omp_get_thread_num();
        size_t *c = cnt + (size_t)t * row;
        memset(c, 0, (size_t)K * sizeof *c);

        /* 1. dem khoi. schedule(static) voi cung n trong cung vung song song -> buoc 3 moi
         * thread duyet lai dung doan i cua minh (OpenMP bao dam), nen cnt khop voi buoc 3. */
        #pragma omp for schedule(static)
        for (size_t i = 0; i < n; i++)
            c[bin_of(x[i], bins) >> s]++;
        /* barrier ngam cuoi omp for: moi hang cnt da xong */

        /* 2. quet: doi cnt[t][k] thanh vi tri ghi dau tien, thu tu (k, t) */
        #pragma omp single
        {
            size_t pos = 0;
            for (int k = 0; k < K; k++) {
                start[k] = pos;
                for (int u = 0; u < T; u++) {
                    size_t v = cnt[(size_t)u * row + k];
                    cnt[(size_t)u * row + k] = pos;
                    pos += v;
                }
            }
            start[K] = pos;   /* = n */
        }
        /* barrier ngam cuoi single */

        /* 3. phan tan: c[k] la con tro ghi cua thread t vao doan khoi k */
        #pragma omp for schedule(static)
        for (size_t i = 0; i < n; i++) {
            uint32_t b = (uint32_t)bin_of(x[i], bins);
            tmp[c[b >> s]++] = b;
        }

        /* 4. dem bin theo khoi. dynamic: khoi nhieu phan tu khong giu chan ca nhom. */
        #pragma omp for schedule(dynamic, 1)
        for (int k = 0; k < K; k++) {
            const size_t lo = (size_t)k << s;
            const size_t hi = lo + blk < (size_t)bins ? lo + blk : (size_t)bins;
            uint64_t *h = out + lo;
            memset(h, 0, (hi - lo) * sizeof *h);
            for (size_t j = start[k]; j < start[k + 1]; j++)
                h[tmp[j] - lo]++;
        }
    }
    double t2 = omp_get_wtime();

    xaligned_free(cnt);
    free(start);
    free(tmp);

    if (tm) {
        tm->t_io      = 0.0;
        tm->t_init    = t1 - t0;
        tm->t_compute = t2 - t1;   /* ca 4 buoc; khong co pha gop rieng */
        tm->t_merge   = 0.0;
        tm->t_total   = t2 - t0;
    }
}
