# ChordStudio v2.4.0 — AI Engine & Workflow Update

[English](README.en.md) · [Trang chủ](https://dat514.github.io/ChordStudio/) · [Tải EXE](https://github.com/dat514/ChordStudio/releases/download/v2.4.0/ChordStudio_v2.4.0.exe)

ChordStudio là ứng dụng Windows miễn phí của dat514 dành cho phân tích hợp âm, tempo, key, cao độ sample và xuất MIDI. Xử lý trên máy người dùng sau khi cài đủ runtime và model cần thiết.

![Bảng hợp âm với dữ liệu minh họa](docs/images/analysis-light.png)

## Có gì mới

### Nhận diện hợp âm và nhịp

| Thành phần | Vai trò |
|---|---|
| BTC | Model hợp âm mặc định, chạy CPU |
| ChordNet | Model hợp âm thay thế; GPU chỉ khi runtime tương thích và xác minh thành công |
| QM Vamp | Công cụ tùy chọn dò phách, BPM và đầu ô nhịp |
| Local BPM | Thuật toán tích hợp, không tải model riêng |

Không còn lựa chọn Low/Chordino, LV-Chordia và ChordFormer cho phân tích hợp âm mới. Bài đã lưu có thể tiếp tục hiển thị tên model lịch sử. Không tự ý xóa thư mục engine cũ.

### Bảng hợp âm và phát nhạc

- Lưới theo phách được dò, giữ mốc nhịp QM thay vì ép toàn bộ về BPM cố định; vạch đậm đánh dấu đầu ô nhịp.
- Hợp âm chính hiển thị ở đầu ô nhịp nếu đang có hợp âm; giữ các chuyển hợp âm giữa ô nhịp. Ô giữ hợp âm để trống. Con trỏ theo phách.
- Nhãn Intro, Verse, Chorus ước lượng nằm dọc ngoài lề, phân vùng bằng màu. Nhận diện cấu trúc là heuristic, không phải model segmentation đã benchmark.
- Click ảnh bìa hoặc video để phát/tạm dừng đúng vị trí.

### Library và công cụ sản xuất nhạc

- Tìm bài đã phân tích và xem model đã dùng. Menu ba chấm cho phép lưu MP3, xóa bài hoặc dọn cache video theo bài được chọn.
- Thư viện hợp âm tìm kiếm, ký hiệu hợp âm, sơ đồ nốt, Pitch Calculator, Circle of Fifths, xuất MIDI hợp âm/bass.
- Sound Analyzer ước lượng nốt, Hz, cents, key; Piano Roll chỉ đọc với octave FL Studio hoặc chuẩn khoa học. Giữ chuột kéo vạch phát và waveform để tua khi đang phát hoặc tạm dừng.
- Hợp âm mẫu là âm nghe thử hợp âm; Metronome là tiếng click theo nhịp; Đếm vào nhịp tạo đoạn đếm trước khi phát. Các thanh âm lượng điều khiển tiếng nghe thử và click, không đổi file nhạc gốc.

### Cài đặt và dung lượng

- Trạng thái model tách biệt chưa cài, tải/cài một phần, chưa xác minh và sẵn sàng. Nút cài/kiểm tra/xóa thay đổi theo trạng thái; chấm xanh báo READY.
- Tiến độ là số byte thực tế đã tải theo từng file nếu biết tổng kích thước. Không giả lập phần trăm khi giải nén, dùng cache hoặc chạy inference.
- Thống kê dung lượng file của BTC, ChordNet và QM Vamp trong thư mục engine (gồm Sonic Annotator và gói cài lưu cục bộ). Không tính file plugin cài bên ngoài thư mục, bộ nhớ RAM/VRAM hay thư mục dữ liệu không liên quan.
- Tái sử dụng thư mục engine cũ; có mục dọn ChordFormer cũ có xác nhận.

![Quản lý engine, dữ liệu demo](docs/images/settings-dark.png)

## Cài đặt và nâng cấp

1. Tắt bản ChordStudio cũ; tải và mở `ChordStudio_v2.4.0.exe` trên Windows 10/11 x64. Bản EXE nhỏ có thể cần mạng lần đầu để chuẩn bị Python riêng và thư viện.
2. Dùng lại thư mục lưu trữ hiện tại. Vào Cài đặt và kiểm tra ChordNet/BTC. Nếu chưa có model, cài model bạn cần theo thông báo xác nhận.
3. Chọn model đã READY. Chọn QM Vamp nếu cần dò phách thực tế, hoặc Local BPM cho lưới nhịp đều.
4. Mở audio/video hợp lệ, phân tích và nghe kiểm tra kết quả trước khi xuất MIDI. Có thể cần phân tích lại bài lưu từ phiên bản cũ để tạo phân đoạn mới.

## YouTube

Cài/cập nhật YouTube helper trong Cài đặt nếu muốn dùng. Hỗ trợ tìm bài và nhập một video. Link playlist bị cảnh báo; có thể chọn riêng video cụ thể. Công cụ thử định dạng audio/video phù hợp, nhưng lỗi 403, giới hạn YouTube hoặc thiếu định dạng vẫn có thể xảy ra. Chỉ tải nội dung bạn có quyền sử dụng; nếu không tải được, nhập file cục bộ hợp lệ.

## Giới hạn

- BTC hiện chỉ tích hợp CPU. ChordNet cài mặc định CPU PyTorch; GPU NVIDIA/AMD không tự được cài và chỉ hiện nếu kiểm tra inference thành công. Không hứa hỗ trợ DirectML.
- Kết quả hợp âm, key, beat và phân đoạn là ước lượng. Sound Analyzer không phải DAW hay trình chỉnh pitch; nhận diện đa âm là gần đúng.
- Chưa xác minh độc lập inference model thật hay EXE trên Windows trong môi trường đóng gói này; người dùng đã duyệt bản TEST 2.3.13. Ảnh tài liệu dùng dữ liệu mô phỏng trong giao diện thật.

Xem [hướng dẫn model](MODEL_SETUP.md), [changelog](CHANGELOG.md) và [build/publish](PUBLISH.md). Ghi công và nguồn upstream tại [THIRD_PARTY.md](docs/THIRD_PARTY.md).
