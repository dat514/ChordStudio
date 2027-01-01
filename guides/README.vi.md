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

## v2.6.0 — Giao diện mềm mại

Giao diện sáng và tối được làm lại: khung bo tròn, nút nổi, màu theo logo, icon nét đồng bộ. Cách dùng và dữ liệu không đổi. Đổi sáng/tối bằng nút ở góc trên bên phải.

## v2.6.1 — Soft Motion

Chọn cách mở bằng ba thẻ trong hộp thoại Windows. Cửa sổ độc lập được chọn sẵn. Có thể đổi ngôn ngữ trước khi mở. Nếu WPF gặp lỗi, ứng dụng dùng lại hộp thoại cũ.

Nhấn Ctrl+K và nhập tên để lọc bài đã phân tích. Bấm tìm trên YouTube để xem trạng thái đang tìm và danh sách kết quả. **Xem** mở tab mới. **Phân tích** mở phần nhập video. Khi đổi từ khóa, kết quả cũ bị bỏ qua.

Ô đang phát bo tròn và đổi theo đồng hồ phát. Rê chuột làm sáng nhẹ từng ô. Menu chọn có hiệu ứng trên trình duyệt hỗ trợ base-select. Tắt hiệu ứng chuyển động trong Windows để giảm hoạt ảnh.

## v2.6.2 — Library & Motion

Nút Thư viện ẩn hoặc mở thanh bên. Các ô hợp âm và nút bên dưới thanh điều hướng có bóng lõm. Phím piano nhấn và nhả theo nốt thay đổi. Vào Cài đặt → Lưu trữ → Làm mới để xem thanh sáng chạy khi đo dung lượng và kết quả theo từng nhóm.

Tìm bài hát → Tìm trên YouTube lưu tối đa 12 truy vấn đã gửi, bao gồm cả liên kết, trong bộ nhớ cục bộ của hồ sơ trình duyệt hiện tại. Bấm để tìm lại. Dấu × xóa một mục, Xóa tất cả xóa cả danh sách. Video 90 phút hiện 1h30p. Video quá 30 phút, trực tiếp hoặc sắp phát có giải thích cạnh nút Phân tích và khi rê chuột.

Khi hiện bài đã phân tích, ứng dụng tải ảnh thu nhỏ YouTube từ i.ytimg.com theo mã video và lưu vào thư mục bài. MP3/WAV được đọc trên máy bằng FFmpeg nếu có ảnh nhúng nhận diện được. Không gửi tệp nhạc cục bộ đi tìm ảnh. Khi thiếu ảnh, biểu tượng nốt nhạc vẫn dùng được. Hiệu ứng đóng hộp thoại cần trình duyệt hỗ trợ chuyển tiếp display và overlay.

## v2.6.3 — Soft Controls

Bấm ngoài cửa sổ Cài đặt hoặc Tìm bài hát để đóng. Kéo thanh trượt từ trong hộp thoại rồi thả bên ngoài vẫn giữ hộp thoại mở. Bấm ngoài yêu cầu xác nhận có tác dụng như Hủy. Khi trình cài cần phản hồi bắt buộc, hãy chọn câu trả lời trong hộp thoại.

Các nút và danh sách chọn dùng bóng lõm như cụm Capo. Hình thức menu thả xuống phụ thuộc hỗ trợ CSS base-select của trình duyệt. Tay nắm thanh tua tròn, thanh cuộn đồng bộ và các khung Công cụ âm nhạc bo góc. Web giới thiệu có thêm thẻ Công cụ.

## v2.6.4 — Soft Contrast

Trong Dò & căn nhịp, các khung gợi ý và trạng thái engine được bo góc. Màu thanh cuộn dọc và viền ô hợp âm đổi theo giao diện sáng hoặc tối.

## v2.6.9 — Export & File Dialogs

- **Lưu MP3 đã xác minh** — Chọn thư mục đích, xuất MP3 thật có thể giải mã và hiện đường dẫn đầy đủ cùng dung lượng. Giữ luồng MP3 hợp lệ nếu có; cache lỗi dùng lại audio gốc có thể phát. Không ghi đè file cũ.
- **Xác nhận lưu** — Hiện đúng file trong Explorer, mở thư mục hoặc sao chép đường dẫn. Hộp thoại giữ nguyên sau khi lưu; hỏi trước khi tạo bản sao tiếp theo trong cùng hộp thoại. Nếu chưa chọn nơi lưu, ưu tiên thư mục Music thực tế của Windows.
- **Hộp thoại Duyệt tùy chỉnh** — Dùng chung modal trong ChordStudio cho lưu MP3, chọn thư mục model, nhập bài local và Sound Analyzer. Có ổ đĩa, thư mục nhanh, tìm kiếm, nhập đường dẫn và tạo thư mục. Escape đóng hộp thoại trên cùng. Trình chọn native tùy chọn và chọn nơi cài/dữ liệu lúc khởi động vẫn dùng hệ điều hành.
- **Bảng hợp âm** — Giữ nguyên lưới liên tục 2.6.8 và các bộ phân tích.

![MP3 receipt](../docs/images/export-mp3-dark.png)

![In-app browser](../docs/images/file-picker-dark.png)

## v2.6.8 — Continuous Grid

- **Bảng hợp âm liên tục** — Mỗi phách thật chiếm đúng một ô đồng đều. Xếp kín từ trái sang phải, kể cả nhịp bất thường, phách lấy đà hoặc điểm chia đoạn. Chỉ hàng cuối bài có thể chưa đủ ô.
- **Nhãn phân đoạn** — Giữ dải nhãn dọc bên trái theo phân đoạn tại phách đầu hàng. Nếu Intro/Verse/Chorus bắt đầu giữa hàng, nhãn màu nhỏ hiện tại đúng ô bắt đầu. Vạch đầu nhịp vẫn ở đúng phách, không thêm phách giả, kéo giãn ô hay tạo hàng trống.
- **Phát nhạc** — Giữ nguyên dữ liệu đã lưu, chỉnh sửa hợp âm, thời điểm phát, MIDI, tông gốc và chỉ số đang phát. Không cần phân tích lại vì lỗi hiển thị.

![Continuous grid / Bảng hợp âm liên tục](../docs/images/grid-continuous-dark.png)

## v2.6.7 — Grid Stability (historical / bản trước)

- **Bảng hợp âm** — Mỗi phách thật chiếm đúng một cột, kể cả ô nhịp bất thường hoặc điểm chia đoạn. Ô nhịp quá dài tự xuống hàng, không làm rộng cả bảng. Cuối hàng có thể còn khoảng trống.
- **Phát nhạc** — Giữ nguyên thời gian, chỉ số phách, nhãn phân đoạn, chỉnh sửa hợp âm và MIDI. Ô giữ hợp âm, N.C. và tông gốc trong thư viện vẫn hoạt động như trước.

![Uniform beat cells / Ô phách đồng đều](../docs/images/grid-irregular-dark.png)

## v2.6.6 — Chord Grid & Keys (historical / bản trước)


- Sửa khoảng hở trong hàng khi số phách giữa các vạch đầu nhịp khác với nhịp đã chọn hoặc khi ranh giới đoạn cắt ngang ô nhịp. Các ô thật được giãn theo số cột cần dùng. Không thêm phách giả, không sửa hợp âm, thời gian phát, dữ liệu chỉnh sửa hoặc MIDI.
- Ô có viền nhưng không có chữ vẫn là phách giữ hợp âm trước. N.C. nghĩa là chưa nhận diện được hợp âm. Phần dư ở cuối hàng hoặc cuối đoạn có thể trống để đoạn tiếp theo bắt đầu ở hàng mới.
- Thư viện và kết quả tìm bài đã phân tích hiển thị tông gốc ước lượng. C là Đô trưởng, F#m là Fa thăng thứ. Có thể nhập tên tông để tìm bài. Dịch tông và capo không đổi tông đã lưu.
- Bài cũ thiếu tông trong thông tin tóm tắt sẽ đọc lại kết quả phân tích trên máy. Nếu không có tông xác định, hiển thị dấu —.


## Ảnh minh họa · v2.6.9

### Thư viện và tông gốc

![Thư viện và tông gốc](../docs/images/library-dark.png)

### Dò & căn nhịp

![Dò & căn nhịp](../docs/images/calibration-dark.png)

### Phân tích sample

![Phân tích sample](../docs/images/sound-dark.png)

### Công cụ

![Công cụ](../docs/images/tools-dark.png)

### Lưu trữ

![Lưu trữ](../docs/images/storage-dark.png)


## v2.6.10 — Explorer File Browser

Hộp thoại Duyệt đọc các thư mục cục bộ từ Quick Access của Explorer (mục ghim và thường dùng), theo thứ tự Explorer. Nhấn ↻ để cập nhật khi đổi mục ghim. Các vị trí chuẩn và ổ đĩa vẫn dùng được nếu không đọc được Explorer. Khi chọn nơi lưu MP3, các MP3 hiện có được hiển thị mặc định cùng định dạng và dung lượng, chỉ xem không ghi đè. Đổi bộ lọc khi chọn audio/video hoặc xem tất cả file khi chọn thư mục. Quay lại, Tiến tới, Thư mục cha và Làm mới đều nằm ngay trong app.
