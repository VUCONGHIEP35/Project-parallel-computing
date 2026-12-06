# Nhật ký dùng AI – Hiếu

### A1
- Thời gian: 20/11/2026
- Người sử dụng: Hiếu
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích:  ánh xạ Zipf vào [0,1) để bin 0 ≈ 38% (s = 1,5) với mọi B; sinh 10^8 phần tử đủ nhanh; normal cho cùng dữ liệu trên mọi máy
- Tóm tắt prompt: Hướng dẫn viết phân phối đảo bit, onebin, sorted và test


### A2
- Thời gian: 28/11/2026 
- Người sử dụng: Hiếu
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: viết script kiểm tra môi trường trước khi build và đo (KE_HOACH mục 6.2): scripts/check_env.sh chạy trong WSL và scripts/check_windows.ps1 chạy phía Windows; phát hiện các lỗi hay gặp trên máy nhóm (repo nằm trong /mnt/c, file CRLF, thiếu OpenMP hoặc sanitizer, CPU lai, topology WSL ảo, RAM cấp cho WSL, chạy pin hoặc power mode thấp)
- Tóm tắt prompt: Hỏi AI nên kiểm tra những gì trước khi build và đo trên máy nhóm (WSL2, CPU lai, RAM cấp cho WSL, nguồn điện, power mode); cách kiểm tra OpenMP và sanitizer bằng chương trình C nhỏ thay vì chỉ xem phiên bản.
