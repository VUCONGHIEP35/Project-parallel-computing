# Đóng góp của các thành viên

Tệp này liệt kê các pull request (PR) của từng người, bổ sung cho Phụ lục A của báo cáo. Số liệu lấy từ
lịch sử Git của nhánh `main` và danh sách PR trên GitHub, đến hết PR #55 (27/12/2026).

## Tổng hợp

| Thành viên | Tài khoản GitHub, tên trong Git | Nhánh | Commit / PR đến 04/12 | Commit / PR đến 27/12 |
|---|---|---|---|---|
| Phạm Minh Hiếu (A) | `Minhuge`, `minhhieu2103` | `minhhieu`, `feat/A-*`, `docs/A-*` | 12 / 7 | 16 / 10 |
| Vũ Công Hiệp (B) | `VUCONGHIEP35`, `HiepHocHUST` | `feat/B-hist`, `feat/B-v6` | 16 / 11 | 20 / 15 |
| Nguyễn Bá Đức Huy (C) | `nbdh7345-design` | `Huydz` | 16 / 13 | 18 / 15 |

Cách đếm:

- **Commit**: các commit trên `main`, không tính commit gộp nhánh.
- **PR**: các PR từ nhánh của từng người đã được gộp vào `main`. Không tính các PR đi theo chiều ngược lại,
  chỉ để cập nhật nhánh cá nhân theo `main` (#7, #12, #19, #26, #29, #30, #37, #39, #43), và PR #11 đã đóng
  mà không gộp.
- Cột "đến 04/12" là số ghi trong Phụ lục A.

Số commit và số PR không phản ánh khối lượng công việc, vì mỗi PR lớn nhỏ khác nhau. Nội dung từng PR nằm ở
các bảng dưới.

## Phạm Minh Hiếu (A)

Sinh và đọc ghi dữ liệu, V1, V2, kiểm tra môi trường đo, đo thử E3, Chương 1, Chương 4 và một phần Chương 5.

| PR | Ngày gộp | Nội dung |
|---|---|---|
| [#6](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/6) | 18/11 | Giao diện `dataset.h`, sinh dữ liệu phân phối đều, `test_io` |
| [#10](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/10) | 20/11 | Các phân phối chuẩn, Zipf, một bin, đã sắp xếp; kiểm tra thống kê các phân phối |
| [#17](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/17) | 21/11 | Đọc ghi tệp `.bin` và ảnh PGM; chương trình `gen_data` |
| [#18](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/18) | 21/11 | V1 `hist_atomic`, V2 `hist_critical`, đối chiếu với V0 |
| [#27](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/27) | 28/11 | Tách thời gian đổi kiểu ảnh (`t_conv`); đọc làm nóng trước khi đo `t_io` |
| [#34](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/34) | 28/11 | `check_env.sh` và `check_windows.ps1`: kiểm tra môi trường trước khi đo |
| [#36](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/36) | 29/11 | Đo thử E3 trên máy A |
| [#47](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/47) | 05/12 | Cập nhật nhật ký AI |
| [#48](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/48) | 06/12 | Rút gọn nhật ký AI |
| [#52](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/52) | 23/12 | Báo cáo: Chương 1, Chương 4, mục 5.3, 5.5, 5.7, bản đầu của mục 3.6, danh mục ký hiệu, Phụ lục B |

## Vũ Công Hiệp (B)

Khung dự án, các phương án V0, V3a, V3b, V4, V5, V6, chương trình và kịch bản đo histogram, thống kê, vẽ hình,
Chương 2 (trừ 2.5), Chương 3 và một phần Chương 5. Khung dự án ban đầu được đưa thẳng lên `main` ở commit
`1b80384` (17/11), không qua PR.

| PR | Ngày gộp | Nội dung |
|---|---|---|
| [#1](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/1) | 17/11 | Giao diện chung `hist.h` |
| [#5](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/5) | 18/11 | Sửa ghi chú trong `hist.h` |
| [#15](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/15) | 21/11 | V0 `hist_seq` và `test_hist` |
| [#16](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/16) | 21/11 | V3a `hist_local_serial`, đối chiếu với V0 |
| [#21](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/21) | 21/11 | Sửa `bin_of` cho NaN và vô cùng; tài liệu histogram |
| [#23](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/23) | 23/11 | V3b `hist_local_parmerge`, V4 `hist_omp_reduce`, nhật ký AI |
| [#24](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/24) | 23/11 | `hist_bench`, kịch bản đo, thu thập cấu hình máy, `summarize.py` |
| [#25](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/25) | 28/11 | CI trên GitHub Actions: test, AddressSanitizer, ThreadSanitizer |
| [#32](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/32) | 28/11 | Bản không đệm `hist_local_nopad` cho E7 |
| [#42](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/42) | 02/12 | Khoảng đệm 256 byte giữa các mảng cục bộ của V3a, V3b |
| [#46](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/46) | 03/12 | `plot.py` và các hình kết quả |
| [#49](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/49) | 06/12 | V5 `hist_partition`, kịch bản E8, E8K |
| [#51](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/51) | 21/12 | Khung báo cáo LaTeX |
| [#53](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/53) | 25/12 | Báo cáo: Chương 2, Chương 3, mục 5.2, 5.4, 5.6, Phụ lục A |
| [#54](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/54) | 25/12 | V6 `hist_file`, đo E9, E9K trên máy B; báo cáo: mục 3.7, 5.8 |

## Nguyễn Bá Đức Huy (C)

Toàn bộ bài tích vô hướng, chạy các lô đo chính trên máy C, mục 2.5, 5.1, 5.9, Chương 6 và Chương 7.

| PR | Ngày gộp | Nội dung |
|---|---|---|
| [#3](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/3) | 17/11 | `docs/machine.md` (cấu hình máy C) và `test_env` |
| [#8](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/8) | 19/11 | D0 `dot_seq`, `dot.h`, `dot_bench`, `test_dot` |
| [#13](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/13) | 20/11 | D1 `dot_reduce`, đối chiếu với tổng Kahan |
| [#20](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/20) | 21/11 | D2 `dot_partial` |
| [#22](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/22) | 22/11 | D3 `dot_partial_fs` (chia sẻ giả) |
| [#28](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/28) | 28/11 | D3b `dot_partial_pad`; hoàn thiện `dot_bench`; kịch bản E6 `run_dot.sh` |
| [#31](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/31) | 28/11 | Đồng bộ nhánh, không đổi tệp nào |
| [#33](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/33) | 28/11 | Chọn các giá trị N cho E6; thêm cột `t_conv` để CSV khớp với `hist_bench` |
| [#38](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/38) | 01/12 | Đồng bộ nhánh, không đổi tệp nào |
| [#40](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/40) | 01/12 | D4 `dot_atomic`, D5 `dot_simd` |
| [#41](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/41) | 02/12 | Đo thử và đo chính E1–E7 trên máy C |
| [#44](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/44) | 03/12 | Đo lại E2–E5, E7 (lô 02/12, sau đó bị loại vì đo sai điều kiện) |
| [#45](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/45) | 03/12 | Đo lại E2–E5, E7 khi cắm sạc, P = 16, thay cho lô 02/12 |
| [#50](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/50) | 06/12 | Đo E8, E8K trên máy C |
| [#55](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/55) | 27/12 | Báo cáo: tóm tắt, mục 2.5, 5.1, 5.9, Chương 6, Chương 7, Phụ lục C |

## Phần viết chung

Mục 5.7 của báo cáo do A và B cùng viết: bản trên `main` là của A (PR #52), sau đó gộp thêm nội dung từ bản B
viết riêng, trong [PR #56](https://github.com/VUCONGHIEP35/Project-parallel-computing/pull/56).

## Sử dụng AI

Phần công cụ AI hỗ trợ được khai báo ở Phụ lục B của báo cáo và trong [docs/ai_log/](docs/ai_log/).
