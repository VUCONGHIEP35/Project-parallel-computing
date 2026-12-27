# Báo cáo LaTeX – Nhóm 7

Khung báo cáo theo `KE_HOACH_BAO_CAO.md` (mục 4, 5) và bố cục của file Word chung. Mỗi người chỉ sửa file phần mình. `main.tex` ghép tất cả lại.

## Biên dịch

Phải dùng **XeLaTeX**, vì báo cáo cần tiếng Việt Unicode và font Times New Roman.

| Ở đâu | Cách làm |
|---|---|
| Máy có TeX Live | `cd bao_cao/latex && make` → ra `main.pdf`. `make sach` xóa file trung gian |
| Overleaf | Tải cả thư mục `bao_cao/latex/` lên → Menu → Compiler: **XeLaTeX**. Hình trong `results/figures/` và `bao_cao/so_do/` phải chép vào `hinh/` |
| VS Code (LaTeX Workshop) | Mở `main.tex`, chọn recipe *latexmk*. File `latexmkrc` đã đặt sẵn XeLaTeX |

Nếu máy không có Times New Roman (Linux, Overleaf), khung tự dùng TeX Gyre Termes, một font gần giống. Bản nộp nên biên dịch trên máy Windows có Times New Roman.

## Ai viết file nào

| File | Nội dung | Người viết |
|---|---|---|
| `thong_tin.tex` | Chữ trên bìa: tên, **MSSV (còn thiếu)**, mã lớp, giảng viên | A |
| `phan_dau/tom_tat.tex` | TÓM TẮT (viết sau cùng) | C |
| `phan_dau/ky_hieu.tex` | DANH MỤC KÝ HIỆU VÀ THUẬT NGỮ | A |
| `chuong/c1_gioi_thieu.tex` | Ch. 1 Giới thiệu bài toán | A |
| `chuong/c2_pcam.tex` | Ch. 2 PCAM (trừ 2.5) | B |
| `chuong/c2_5_pcam_tich_vo_huong.tex` | 2.5 PCAM cho tích vô hướng | C |
| `chuong/c3_cai_dat.tex` | Ch. 3 Cài đặt các phương án histogram | B |
| `chuong/c3_v5_chia_khoi.tex` | 3.6 Dồn dữ liệu theo dải bin trước khi đếm (V5) | A |
| `chuong/c4_moi_truong.tex` | Ch. 4 Môi trường và phương pháp đo | A |
| `chuong/c5/c5_1_tang_toc.tex` | 5.1 Tăng tốc theo số luồng | C |
| `chuong/c5/c5_2_so_bin.tex` | 5.2 Ảnh hưởng của số bin | B |
| `chuong/c5/c5_3_phan_phoi.tex` | 5.3 Ảnh hưởng của phân phối dữ liệu đến tranh chấp | A |
| `chuong/c5/c5_4_tung_pha.tex` | 5.4 Thời gian khởi tạo, đếm và gộp | B |
| `chuong/c5/c5_5_anh.tex` | 5.5 Ứng dụng: histogram ảnh | A |
| `chuong/c5/c5_6_khoang_dem.tex` | 5.6 Tác dụng của khoảng đệm giữa các mảng đếm riêng | B |
| `chuong/c5/c5_chia_khoi.tex` | 5.7 Xử lý khi số bin lớn (E8) | A, B |
| `chuong/c5/c5_file_lon.tex` | 5.8 Tệp lớn hơn bộ nhớ trống: V6 (E9) | B |
| `chuong/c5/c5_7_tong_hop.tex` | 5.9 Tổng hợp và khuyến nghị | C |
| `chuong/c6_tich_vo_huong.tex` | Ch. 6 Tích vô hướng | C |
| `chuong/c7_ket_luan.tex` | Ch. 7 Kết luận | C |
| `phan_cuoi/tai_lieu_tham_khao.bib` | Tài liệu tham khảo | Cả nhóm thêm, C gom |
| `phan_cuoi/phu_luc_a.tex` | Phụ lục A. Phân công và đóng góp | B |
| `phan_cuoi/phu_luc_b.tex` | Phụ lục B. Sử dụng AI | A |
| `phan_cuoi/phu_luc_c.tex` | Phụ lục C. Hướng dẫn chạy lại | C |

Chỉ người giữ khung sửa `dinh_dang.tex` (định dạng) và `main.tex` (thứ tự ghép).

Tên mục đã đặt sẵn theo kế hoạch. Mỗi mục có một dòng `\ghichu{...}` (chữ nghiêng xám) ghi việc cần viết. Các ghi chú đang được ẩn bằng `\hienghichufalse` trong `main.tex`; muốn hiện lại thì đổi thành `\hienghichutrue`.

Ô viền xám `\chotrong{...}` đánh dấu bảng chưa điền. Ô này **không ẩn** theo ghi chú, để không nộp nhầm bản còn thiếu. Điền bảng xong thì xóa dòng `\chotrong`.

## Định dạng đã cài sẵn

Không chỉnh định dạng tay trong file chương.

| Thành phần | Định dạng |
|---|---|
| Trang | A4. Lề trái 3,5 · phải 2,5 · trên 2 · dưới 2 cm. Bìa: trái 2,5 · phải 2 cm, giống file Word |
| Nội dung | Times New Roman 13, đều hai bên, dòng đầu đoạn lùi vào 1 cm, giãn dòng 1,1, cách trước 3 pt |
| Chương | `\chapter{TÊN IN HOA}` → "CHƯƠNG 1. TÊN", đậm, căn giữa, sang trang mới |
| Mục | `\section{...}` → 1.1, `\subsection{...}` → 1.1.1. Không xuống cấp thứ 4 |
| Chú thích | 12 pt, nghiêng. Hình chú thích ở dưới, bảng chú thích ở trên. Đánh số theo chương |
| Bảng | 12 pt, giãn dòng 1,0 (tự áp dụng). Kẻ kín: có khung ngoài và đường kẻ giữa các ô |
| Mã nguồn | Consolas 10,5 trên nền xám nhạt, chú thích "Mã 3.1" |
| Số trang | Giữa, cuối trang. Bìa không đánh số, từ trang Tóm tắt đánh 1, 2, 3 liên tục đến hết |

## Mẫu dùng nhanh

**Hình** (file tìm trong `hinh/`, `../so_do/`, `../../results/figures/`; chưa có file thì hiện ô chờ):

```latex
Hình~\ref{hinh:tangtoc} cho thấy …
\hinh{hinh_5_1_report.png}{Tăng tốc theo số luồng, dữ liệu đều, B = 256}{hinh:tangtoc}
\hinh[12cm]{ten_file.png}{Chú thích}{hinh:nhan}      % đổi độ rộng
```

**Bảng** (chữ căn trái dùng `L{rộng}`, số căn phải dùng `R{rộng}`; kẻ kín bằng `|` giữa các cột và `\hline` sau mỗi hàng):

```latex
Bảng~\ref{bang:tiso} cho thấy …
\begin{table}[htbp]
  \centering
  \caption{Tỉ số thời gian V3b / V4, E2, dữ liệu đều, N = $10^8$, 16 luồng}\label{bang:tiso}
  \begin{tabular}{|L{2cm}|R{4.5cm}|R{4.5cm}|}
    \hline
    \textbf{B} & \textbf{Trước khi sửa (01/12)} & \textbf{Sau khi sửa (03/12)} \\ \hline
    16  & 40,6 / 16,7 = 2,4 & 15,8 / 13,7 = 1,15 \\ \hline
  \end{tabular}
\end{table}
```

**Mã nguồn** (tối đa 15 dòng):

```latex
\begin{lstlisting}[caption={Bản tuần tự V0}, label={ma:v0}]
for (size_t i = 0; i < n; i++)
    out[bin_of(x[i], bins)]++;
\end{lstlisting}
```

**Công thức** (tự đánh số (2.1), (2.2)…):

```latex
\begin{equation}
  S = \frac{T(\mathrm{V0})}{T(\text{phương án})}\label{ct:tangtoc}
\end{equation}
Theo~\eqref{ct:tangtoc} …
```

Trong công thức, số thập phân viết `8{,}9`. Ở chữ thường cứ gõ `8,9`.

**Trích dẫn:** thêm mục vào `phan_cuoi/tai_lieu_tham_khao.bib`, rồi trong bài viết `\cite{foster1995}` → [1]. Tài liệu được đánh số theo thứ tự trích dẫn. Khi bài đã có `\cite`, xóa dòng `\nocite{*}` trong `main.tex`.

**Tham chiếu chéo:** `mục~\ref{muc:chiphi}`, `Chương~\ref{chuong:ketqua}`. Các nhãn đã đặt sẵn nằm ngay sau mỗi `\section`.

## Quy ước khi làm chung

- Mỗi người làm trên nhánh riêng và chỉ sửa file của mình, nên gần như không bị xung đột khi gộp.
- Trước khi đẩy lên, biên dịch lại cả `main.tex` và kiểm tra không có lỗi.
- Không đưa `main.pdf` và file trung gian lên Git (`.gitignore` đã chặn). Chỉ thêm PDF khi nộp.
- Cách viết (5 bước cho mục kết quả, thuật ngữ, cách ghi số) theo `KE_HOACH_BAO_CAO.md` mục 4.4.
