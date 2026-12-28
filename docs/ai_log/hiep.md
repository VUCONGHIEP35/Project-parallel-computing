# Nhật ký dùng AI – Hiệp

### B1
- Thời gian: 18/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: kiểm tra môi trường WSL, ghi cấu hình máy đo (`docs/machine2.md`), viết lại phần cài đặt và kiểm tra trong `README.md`; số liệu cấu hình lấy từ các lệnh Hiệp tự chạy (lscpu, free, gcc --version, nproc)
- Tóm tắt prompt: Hướng dẫn cách cài đặt và kiểm tra môi trường; ghi lại cấu hình máy.

### B2
- Thời gian: 18/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: hỗ trợ viết bản tuần tự V0 `hist_seq` và kiểm thử `tests/test_hist.c` (ca biết trước đáp án, giá trị biên, n = 0, một bin, dữ liệu đều 10^6 phần tử với B đến 2^20)
- Tóm tắt prompt: Giải thích `src/hist/hist_seq.c`; viết `test_hist.c`.

### B3
- Thời gian: 21/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: viết V3a `hist_local_serial`: mỗi luồng đếm vào một mảng cục bộ có đệm 64 byte, sau đó một luồng gộp tuần tự; thêm hai kiểm thử đối chiếu với V0
- Tóm tắt prompt: Thiết kế V3a theo kiểu mỗi luồng tính histogram cục bộ, và một luồng gộp tuần tự.

### B4
- Thời gian: 22/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: kiểm tra bản V3b `hist_local_parmerge` Hiệp tự viết; AI chỉ ra bước gộp vẫn chạy tuần tự như V3a và sửa thành gộp song song theo bin, mỗi bin chỉ do một luồng ghi
- Tóm tắt prompt: Hỏi AI bản V3b tự viết đã đúng bước gộp song song chưa.

### B5
- Thời gian: 06/12/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: tìm hiểu cách xử lý khi số bin lớn, các mảng cục bộ không còn vừa bộ nhớ đệm; AI đề xuất cách dồn dữ liệu theo dải bin trước khi đếm, viết V5 `hist_partition`, kiểm thử đối chiếu với V0 và kịch bản đo E8, E8K
- Tóm tắt prompt: Tìm hiểu những phương pháp xử lý khi số bin quá lớn; hỏi bước đếm theo dải khác gì tính thẳng ra bin, ngưỡng của V5 là gì; yêu cầu sửa và soạn thí nghiệm E8.

### B6
- Thời gian: 25/12/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.6
- Mục đích: tìm hiểu cách xử lý khi tệp dữ liệu lớn hơn bộ nhớ; AI giải thích cách đọc và đếm theo khối, viết V6 `hist_file`, kiểm thử đối chiếu với V0, phần đọc tệp lớn và phần sinh tệp lớn hơn RAM
- Tóm tắt prompt: Hỏi cách xử lý khi dữ liệu không vừa RAM và cách đó có song song hóa được không; yêu cầu cài bản V6: mỗi luồng tự nạp từng khối từ tệp vào RAM rồi đếm vào histogram cục bộ của mình.

### B7
- Thời gian: 25/12/2026 và 27/12/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.6
- Mục đích: đo V6 (E9, E9K) trên máy của Hiệp và viết, chỉnh sửa báo cáo: viết mục 3.7 và 5.8; vẽ lại Hình 3.1; sửa mục 5.2, 5.9, phần tóm tắt và chương 7; đổi tên một số chương, mục; kẻ kín các bảng; gộp mục 5.7; lập `CONTRIBUTIONS.md`
- Tóm tắt prompt: Điền kết quả đo vào báo cáo, viết rõ cấu hình đo; đặt lại tên các phương án cài đặt để người đọc hiểu ngay khi không có ngữ cảnh.
