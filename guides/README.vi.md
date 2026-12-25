# ChordStudio — Hướng dẫn tiếng Việt

[Trang chính](../README.md) · [Website](https://dat514.github.io/ChordStudio/vi.html) · [Thay đổi](../CHANGELOG.md)

![Giao diện](../docs/images/analysis-light.png)

## Sử dụng

- Mở EXE, chọn cửa sổ ChordStudio (WebView2), cửa sổ Edge/Chrome độc lập hoặc trình duyệt.
- Vào Cài đặt → Engine để cài và kiểm tra BTC, ChordNet hoặc LV-Chordia. Ưu tiên Beat This! final0 cho nhịp, CASM khi đã xác minh; QM Vamp / Local BPM là dự phòng.
- Nhập file hoặc video YouTube có quyền sử dụng. Bảng hợp âm chỉ rõ đầu ô nhịp, các ô giữ trống, phân đoạn ước lượng. Bấm ô hoặc kéo thanh thời gian để tua.
- Với bài local cũ bị lệch, thử phân tích lại để sử dụng timeline PCM đồng nhất mới. Không cần xóa model hay thư viện.
- Sound Analyzer: cài Basic Pitch (đa âm) và CREPE full (đơn âm), chọn ưu tiên AI. YIN hỗ trợ sub-bass. Nốt gốc khác với key trưởng/thứ; âm FX không có hòa thanh rõ có thể không xác định được key.
- Giới hạn sample 10 phút / 300 MiB. Ctrl + cuộn để zoom, chuột giữa hoặc Space + kéo để pan; bấm Space riêng để phát/dừng về điểm tua. Viewer chỉ đọc, không chỉnh sửa âm thanh.

## Tài liệu

[Cài model](MODEL_SETUP.md) · [Cấu trúc nguồn](REPOSITORY_LAYOUT.md) · [Phát hành](PUBLISH.md) · [Kiểm thử](TEST_REPORT.md)

Ảnh demo dùng dữ liệu kiểm thử, không phải benchmark. Model tải riêng, xử lý cục bộ; cần kiểm tra thực tế trên Windows trước khi phát hành.

## v2.5.2 — Cài đặt lần đầu và dung lượng

Không cần tự cài Python hệ thống theo thiết kế của launcher mới. Mở EXE và đồng ý tải runtime riêng nếu chưa có; cần Internet ở lần đầu. Basic Pitch có thể cần Python 3.10 riêng, do launcher hỗ trợ tải khi được đồng ý. Chọn Tiếng Việt hoặc English tại cửa sổ mở app. Cài đặt → Lưu trữ hiển thị tổng dung lượng, thanh phân bổ, từng model, ổ đĩa và nút Làm mới. Xóa model quản lý hoặc bài hát/cache video có xác nhận; không xóa file xuất bên ngoài. Sound Analyzer có thêm Peak/RMS, thời lượng, số nốt và thông báo khi không có cao độ ổn định. Dung lượng tải model là khoảng ước tính, không phải số đo chính xác. Cần kiểm tra cài lần đầu và AI thật trên Windows sạch trước phát hành.
