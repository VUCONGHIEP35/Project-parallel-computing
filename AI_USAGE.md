# Công khai việc sử dụng AI

Tệp này gộp các mục sử dụng AI đã đưa vào Phụ lục B của báo cáo. Nhật ký từng người nằm trong [docs/ai_log/](docs/ai_log/).

## Lịch sử

### Hiếu

#### A1
- Thời gian: 20/11/2026
- Người sử dụng: Hiếu
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: ánh xạ Zipf vào [0,1) để bin 0 ≈ 38% (s = 1,5) với mọi B; sinh 10^8 phần tử đủ nhanh; normal cho cùng dữ liệu trên mọi máy
- Tóm tắt prompt: Hướng dẫn viết phân phối đảo bit, onebin, sorted và test

#### A2
- Thời gian: 28/11/2026
- Người sử dụng: Hiếu
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: viết script kiểm tra môi trường trước khi build và đo (KE_HOACH mục 6.2): scripts/check_env.sh chạy trong WSL và scripts/check_windows.ps1 chạy phía Windows; phát hiện các lỗi hay gặp trên máy nhóm (repo nằm trong /mnt/c, file CRLF, thiếu OpenMP hoặc sanitizer, CPU lai, topology WSL ảo, RAM cấp cho WSL, chạy pin hoặc power mode thấp)
- Tóm tắt prompt: Hỏi AI nên kiểm tra những gì trước khi build và đo trên máy nhóm (WSL2, CPU lai, RAM cấp cho WSL, nguồn điện, power mode); cách kiểm tra OpenMP và sanitizer bằng chương trình C nhỏ thay vì chỉ xem phiên bản.

### Hiệp

#### B1
- Thời gian: 18/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: kiểm tra môi trường WSL, ghi cấu hình máy đo (`docs/machine2.md`), viết lại phần cài đặt và kiểm tra trong `README.md`; số liệu cấu hình lấy từ các lệnh Hiệp tự chạy (lscpu, free, gcc --version, nproc)
- Tóm tắt prompt: Hướng dẫn cách cài đặt và kiểm tra môi trường; ghi lại cấu hình máy.

#### B2
- Thời gian: 18/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: hỗ trợ viết bản tuần tự V0 `hist_seq` và kiểm thử `tests/test_hist.c` (ca biết trước đáp án, giá trị biên, n = 0, một bin, dữ liệu đều 10^6 phần tử với B đến 2^20)
- Tóm tắt prompt: Giải thích `src/hist/hist_seq.c`; viết `test_hist.c`.

#### B3
- Thời gian: 21/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: viết V3a `hist_local_serial`: mỗi luồng đếm vào một mảng cục bộ có đệm 64 byte, sau đó một luồng gộp tuần tự; thêm hai kiểm thử đối chiếu với V0
- Tóm tắt prompt: Thiết kế V3a theo kiểu mỗi luồng tính histogram cục bộ, và một luồng gộp tuần tự.

#### B4
- Thời gian: 22/11/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: kiểm tra bản V3b `hist_local_parmerge` Hiệp tự viết; AI chỉ ra bước gộp vẫn chạy tuần tự như V3a và sửa thành gộp song song theo bin, mỗi bin chỉ do một luồng ghi
- Tóm tắt prompt: Hỏi AI bản V3b tự viết đã đúng bước gộp song song chưa.

#### B5
- Thời gian: 06/12/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: tìm hiểu cách xử lý khi số bin lớn, các mảng cục bộ không còn vừa bộ nhớ đệm; AI đề xuất cách dồn dữ liệu theo dải bin trước khi đếm, viết V5 `hist_partition`, kiểm thử đối chiếu với V0 và kịch bản đo E8, E8K
- Tóm tắt prompt: Tìm hiểu những phương pháp xử lý khi số bin quá lớn; hỏi bước đếm theo dải khác gì tính thẳng ra bin, ngưỡng của V5 là gì; yêu cầu sửa và soạn thí nghiệm E8.

#### B6
- Thời gian: 25/12/2026
- Người sử dụng: Hiệp
- Công cụ/mô hình: Claude Opus 5.6
- Mục đích: tìm hiểu cách xử lý khi tệp dữ liệu lớn hơn bộ nhớ; AI giải thích cách đọc và đếm theo khối, viết V6 `hist_file`, kiểm thử đối chiếu với V0, phần đọc tệp lớn và phần sinh tệp lớn hơn RAM
- Tóm tắt prompt: Hỏi cách xử lý khi dữ liệu không vừa RAM và cách đó có song song hóa được không; yêu cầu cài bản V6: mỗi luồng tự nạp từng khối từ tệp vào RAM rồi đếm vào histogram cục bộ của mình.

### Huy

#### C1
- Thời gian: 21/11/2026
- Người sử dụng: Huy
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: Tham khảo phương án so sánh cho D3: dùng D3b làm đối chứng, giống hệt D3 trừ khoảng đệm 64 byte cho mỗi tổng riêng, để chênh lệch thời gian giữa D3 và D3b phản ánh riêng tác hại của chia sẻ giả; so thêm D3b với D2 để thấy chi phí của việc ghi tổng riêng ra bộ nhớ ở mỗi vòng lặp.
- Tóm tắt prompt: Gợi ý thêm phương án thiết kế song song để so sánh với thiết kế D1, D2.

#### C2
- Thời gian: 30/11/2026
- Người sử dụng: Huy
- Công cụ/mô hình: Claude Opus 5.5
- Mục đích: Tham khảo phương án so sánh cho D5: so D5 với D1 (chỉ khác nhau ở vector hóa) và với D0, ở một luồng và nhiều luồng, với dữ liệu vừa bộ nhớ đệm và dữ liệu nằm trong RAM, để thấy khi nào vector hóa có lợi và khi nào bị giới hạn bởi băng thông bộ nhớ.
- Tóm tắt prompt: Gợi ý thiết kế D5 và so sánh D5 với D1.

## Tuyên bố

- Nhóm có dùng Claude (Anthropic) trong quá trình làm bài: giải thích kiến thức, gợi ý thiết kế, viết và sửa một phần mã nguồn, kiểm thử và kịch bản. Các mục ở trên là những mục nhóm đưa vào báo cáo.
- Mã histogram được đối chiếu từng bin với bản tuần tự V0 bằng `make test`. Mỗi dòng số đo trong `results/raw/` đều có cột `ok` ghi kết quả đối chiếu với đáp án.
- Số liệu trong báo cáo lấy từ các lần đo thật trên máy của nhóm, không do AI tạo ra.
- Nhóm chịu trách nhiệm về toàn bộ mã nguồn, số liệu và nội dung báo cáo.
