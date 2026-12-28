# Histogram song song cho dữ liệu lớn (OpenMP)

Cài đặt, kiểm thử và đo hiệu năng tám phương án tính histogram bằng C11 và OpenMP trên CPU nhiều lõi, kèm bài toán tích vô hướng hai vector.

Bài tập lớn học phần Tính toán song song (MI4364), Đại học Bách khoa Hà Nội, nhóm 7.

**Mục lục:** [Bài toán](#bài-toán) · [Kết quả](#kết-quả) · [Cài đặt](#cài-đặt) · [Chạy chương trình](#chạy-chương-trình) · [Chạy lại thí nghiệm](#chạy-lại-thí-nghiệm) · [Cấu trúc thư mục](#cấu-trúc-thư-mục) · [Tài liệu](#tài-liệu) · [Thành viên](#thành-viên)

## Bài toán

Cho N số thực trong [0, 1) và B khoảng bằng nhau (bin). Cần đếm xem mỗi bin có bao nhiêu phần tử:

```
bin(x) = min(floor(x * B), B - 1)
hist[bin(x)] += 1
```

Bản tuần tự chỉ là một vòng lặp. Khi nhiều luồng cùng chạy, hai luồng có thể cùng tăng một ô `hist[b]` và làm mất lần đếm. Nếu đồng bộ từng lần tăng thì kết quả đúng nhưng rất chậm. Dự án so sánh các cách giải quyết việc này khi thay đổi số luồng, số bin, phân phối dữ liệu và kích thước dữ liệu.

| Mã | Hàm | Ý tưởng |
|---|---|---|
| V0 | `hist_seq` | Tuần tự, làm mốc so sánh và đáp án đối chiếu |
| V1 | `hist_atomic` | Mảng đếm chung, mỗi lần tăng là một lệnh `omp atomic` |
| V2 | `hist_critical` | Mảng đếm chung, mỗi lần tăng nằm trong `omp critical` |
| V3a | `hist_local_serial` | Mỗi luồng một mảng đếm riêng, gộp tuần tự |
| V3b | `hist_local_parmerge` | Mỗi luồng một mảng đếm riêng, gộp song song theo bin |
| V4 | `hist_omp_reduce` | `reduction` trên mảng của OpenMP |
| V5 | `hist_partition` | Dồn dữ liệu theo dải bin rồi mới đếm, dùng khi số bin rất lớn |
| V6 | `hist_file` | Mỗi luồng tự đọc và đếm từng khối của tệp, dùng khi tệp lớn hơn bộ nhớ trống |

Bài tích vô hướng có bảy phương án (`dot_seq`, `dot_reduce`, `dot_partial`, `dot_partial_fs`, `dot_partial_pad`, `dot_atomic`, `dot_simd`).

## Kết quả

### Tính đúng

| Kiểm tra | Kết quả |
|---|---|
| `make test`: đối chiếu từng bin với V0, chạy với 1, 2, 4, 8 luồng | 22 đạt, 0 trượt |
| `make debug`: chạy lại với AddressSanitizer và UBSan | 22 đạt, 0 trượt |
| `make tsan`: tìm tranh chấp dữ liệu bằng ThreadSanitizer | Đạt với V0–V5 và tích vô hướng; V6 chưa chạy |
| Mọi dòng số đo trong `results/raw/` | 10.745 dòng, tất cả đều có `ok = 1` (khớp đáp án) |

### Hiệu năng

Máy đo chính: Intel Core Ultra 7 155H (16 lõi, 22 luồng), WSL2 Ubuntu 24.04, GCC 13.3, `-O3 -march=native`. Mỗi số là trung vị của 7 lần đo. Cấu hình đầy đủ ở [docs/machine.md](docs/machine.md).

**N = 10⁸, dữ liệu đều, 16 luồng (V0 chạy 1 luồng).** Tăng tốc tính so với V0.

| Phương án | B = 256: thời gian | B = 256: tăng tốc | B = 1.048.576: thời gian | B = 1.048.576: tăng tốc |
|---|---:|---:|---:|---:|
| V0 tuần tự | 128,0 ms | 1,0 | 241,2 ms | 1,0 |
| V1 atomic | 679,7 ms | 0,19 | 139,8 ms | 1,7 |
| V2 critical | 21.238 ms | 0,006 | – | – |
| V3a mảng riêng, gộp tuần tự | 15,3 ms | 8,4 | – | – |
| V3b mảng riêng, gộp song song | 16,2 ms | 7,9 | 221,2 ms | 1,1 |
| V4 reduction | **14,4 ms** | **8,9** | 234,6 ms | 1,0 |
| V5 dồn theo dải bin | – | – | **101,4 ms** | **2,4** |

Dấu – là không đo trong thí nghiệm đó.

![Tăng tốc theo số luồng](results/figures/hinh_5_1_report.png)

- **Tệp lớn hơn bộ nhớ trống:** V6 đếm tệp 3,73 GiB với nhiều nhất 68,8 MiB bộ nhớ ở 16 luồng. So với 1 luồng, tổng thời gian chỉ nhanh 1,46 lần vì bị giới hạn bởi tốc độ đọc ổ đĩa. Số này đo trên máy khác (i7-12700H, Windows).
- **Tích vô hướng:** `dot_reduce` nhanh 5,3 lần ở 16 luồng với N = 10⁸ (13,3 ms so với 70,5 ms), giới hạn bởi băng thông bộ nhớ.

### Nên chọn phương án nào

| Tình huống | Nên dùng |
|---|---|
| B ≤ 262.144 | V4 hoặc V3b |
| B từ khoảng 1 triệu, N ≥ 10⁷, dữ liệu đều | V5 |
| B từ khoảng 1 triệu, N = 10⁸, dữ liệu lệch mạnh hoặc chưa biết trước | V3b |
| Tệp lớn hơn bộ nhớ trống | V6 |

Các ngưỡng này đo trên máy ở trên, máy khác có thể khác.

## Cài đặt

**Yêu cầu:** Linux hoặc Windows 10/11 với WSL2, GCC 13 trở lên có OpenMP, GNU Make. Python 3.8 trở lên nếu muốn tổng hợp số liệu.

**1. Cài WSL2** (chỉ cần trên Windows). Mở PowerShell bằng quyền Administrator:

```powershell
wsl --install -d Ubuntu-24.04
```

Khởi động lại máy nếu được yêu cầu, rồi mở Ubuntu và tạo tài khoản. Các lệnh từ đây trở đi chạy trong Ubuntu.

**2. Cài công cụ biên dịch:**

```bash
sudo apt update && sudo apt install -y build-essential git python3
```

**3. Tải mã nguồn.** Nên đặt trong thư mục của Linux (`~`), không đặt trong `/mnt/c` hay `/mnt/d` vì đọc ghi chậm:

```bash
cd ~
git clone https://github.com/VUCONGHIEP35/Project-parallel-computing.git
cd Project-parallel-computing
```

**4. Kiểm tra môi trường, biên dịch và chạy kiểm thử:**

```bash
bash scripts/check_env.sh   # kiểm tra GCC, OpenMP, CPU, RAM
make                        # biên dịch vào build/release/
make test                   # dòng cuối phải là: Test: 22 dat, 0 truot
```

`check_env.sh` báo `[FAIL]` thì phải sửa trước khi biên dịch. `[WARN]` thì vẫn biên dịch được, nhưng số đo có thể không đại diện.

Các lệnh `make` khác:

| Lệnh | Việc |
|---|---|
| `make debug` | Kiểm thử với AddressSanitizer và UBSan |
| `make tsan TSAN_CC=clang-18` | Kiểm thử với ThreadSanitizer, cần `sudo apt install clang-18 libomp-18-dev` |
| `make flags` | In phiên bản GCC và cờ biên dịch |
| `make clean` | Xóa thư mục `build/` |

## Chạy chương trình

Sau khi `make`, ba chương trình nằm trong `build/release/bin/`.

**So sánh các phương án trên dữ liệu sinh sẵn trong bộ nhớ:**

```bash
build/release/bin/hist_bench --dist uniform --n 1e7 --bins 256 --threads 1,4,8 \
    --variants hist_seq,hist_local_parmerge,hist_omp_reduce > ketqua.csv
python3 analysis/summarize.py ketqua.csv    # trung vị, tăng tốc, hiệu suất
```

**Đếm một tệp theo từng khối (V6),** không nạp cả tệp vào bộ nhớ:

```bash
mkdir -p data/large
build/release/bin/gen_data big uniform 1e8 1 data/large/u.bin    # khoảng 400 MB
build/release/bin/hist_bench --stream data/large/u.bin --bins 256 --threads 1,8
```

**Histogram của ảnh xám PGM:**

```bash
mkdir -p data/large
build/release/bin/gen_data image 4096 4096 1 data/large/anh.pgm
build/release/bin/hist_bench --image data/large/anh.pgm --bins 256 --threads 1,8 \
    --variants hist_seq,hist_local_parmerge,hist_omp_reduce
```

**Tích vô hướng:**

```bash
build/release/bin/dot_bench --n 1e8 --threads 1,8 --variants dot_seq,dot_reduce,dot_simd
```

Các tùy chọn chính của `hist_bench`:

| Tùy chọn | Ý nghĩa | Mặc định |
|---|---|---|
| `--dist` | Phân phối: `uniform`, `normal`, `zipf1.1`, `zipf1.5`, `onebin`, `sorted` | `uniform` |
| `--n` | Số phần tử, nhận cả dạng `1e8` | `1e6` |
| `--bins` | Số bin | `256` |
| `--threads` | Số luồng | số luồng tối đa của máy |
| `--variants` | Tên hàm cần đo, xem danh sách bằng `--list` | tất cả (V1, V2 rất chậm khi N lớn) |
| `--runs` | Số lần đo mỗi cấu hình | `7` |

Tùy chọn nào cũng nhận nhiều giá trị cách nhau bằng dấu phẩy, trừ `--runs`. Kết quả in ra dạng CSV, mỗi dòng là một lần đo: các cột `t_*` là thời gian từng pha tính bằng giây, `ok = 1` nghĩa là kết quả khớp với đáp án tuần tự.

## Chạy lại thí nghiệm

Trước khi đo, cắm sạc, chọn chế độ nguồn Best performance và đóng các chương trình khác.

```bash
PILOT=b scripts/run_hist.sh E2     # chạy thử cấu hình nhỏ, vài giây -> results/pilot/b/
P=16 scripts/run_all.sh            # E1–E7, khoảng 70 phút trên máy đo chính -> results/raw/
P=16 scripts/run_hist.sh E8        # số bin lớn (V5)
```

`P` là số lõi vật lý của máy. Bỏ `P` thì script tự đọc từ `lscpu`, nhưng WSL2 có thể báo sai trên CPU lai.

| Thí nghiệm | Nội dung |
|---|---|
| E1 | Tăng tốc theo số luồng |
| E2 | Ảnh hưởng của số bin |
| E3 | Ảnh hưởng của phân phối dữ liệu |
| E4 | Thời gian từng pha: khởi tạo, đếm, gộp |
| E5 | Histogram ảnh |
| E6 | Tích vô hướng |
| E7 | Tác dụng của khoảng đệm giữa các mảng đếm riêng |
| E8, E8K | V5 khi số bin lớn; E8K đổi kích thước dải |
| E9, E9K | V6 với tệp lớn; đo trên Windows bằng `scripts/run_e9.ps1` |

Vẽ lại các hình của báo cáo từ số liệu có sẵn bằng `python3 analysis/plot.py`. Lệnh này cần `matplotlib` và hai font Times New Roman, Lato.

## Cấu trúc thư mục

```
apps/       chương trình đo và sinh dữ liệu
include/    header dùng chung
src/        hist/ các phương án histogram, dot/ tích vô hướng, common/ sinh và đọc ghi dữ liệu
tests/      kiểm thử
scripts/    kiểm tra môi trường, chạy thí nghiệm
analysis/   tổng hợp số liệu, vẽ hình
results/    raw/ số đo gốc, pilot/ đo thử, figures/ hình
docs/       giao diện hàm, cấu hình máy, nhật ký AI, biên bản họp
bao_cao/    báo cáo LaTeX và sơ đồ
```

## Tài liệu

- [Báo cáo LaTeX và cách biên dịch](bao_cao/latex/README.md)
- [Giao diện hàm, định dạng tệp, cách thêm một phương án mới](docs/interfaces.md)
- Cấu hình máy: [máy đo chính](docs/machine.md), [máy của Hiệp, dùng đo E9](docs/machine2.md)
- [Đóng góp của từng thành viên](CONTRIBUTIONS.md)
- [Sử dụng AI](AI_USAGE.md) và [nhật ký từng người](docs/ai_log/)

## Thành viên

| Thành viên | Phần việc chính |
|---|---|
| Phạm Minh Hiếu | Sinh và đọc ghi dữ liệu, V1, V2, thí nghiệm E3, E5 |
| Vũ Công Hiệp | Khung dự án, V0, V3–V6, thí nghiệm E2, E4, E7–E9 |
| Nguyễn Bá Đức Huy | Tích vô hướng, chạy các lô đo chính, thí nghiệm E1, E6 |

Giảng viên hướng dẫn: TS. Vũ Thành Nam.
