# ChordStudio v2.6.6 — Chord Grid & Keys

27/12/2026 · Windows 10/11 x64

## Tiếng Việt

- Sửa khoảng hở trong hàng khi số phách giữa các vạch đầu nhịp khác với nhịp đã chọn hoặc khi ranh giới đoạn cắt ngang ô nhịp. Các ô thật được giãn theo số cột cần dùng. Không thêm phách giả, không sửa hợp âm, thời gian phát, dữ liệu chỉnh sửa hoặc MIDI.
- Ô có viền nhưng không có chữ vẫn là phách giữ hợp âm trước. N.C. nghĩa là chưa nhận diện được hợp âm. Phần dư ở cuối hàng hoặc cuối đoạn có thể trống để đoạn tiếp theo bắt đầu ở hàng mới.
- Thư viện và kết quả tìm bài đã phân tích hiển thị tông gốc ước lượng. C là Đô trưởng, F#m là Fa thăng thứ. Có thể nhập tên tông để tìm bài. Dịch tông và capo không đổi tông đã lưu.
- Bài cũ thiếu tông trong thông tin tóm tắt sẽ đọc lại kết quả phân tích trên máy. Nếu không có tông xác định, hiển thị dấu —.

## English

- Irregular measures now distribute their columns across real beat cells. No artificial beats or timing changes. Blank bordered cells still indicate held chords.
- The sidebar and analyzed-song results show searchable original keys. Missing metadata falls back to the saved analysis without modifying the recording or running inference again.

## Verification / Kiểm thử

63 Python tests passed. Chromium verified 87 source cells at 1440, 1024 and 390 px, including active-cell mapping and gaps within rows. The workspace suite passed at six viewport sizes. Tests used fixtures rather than the recording shown in the screenshot.

EXE x64 build chéo từ Linux, chưa ký số và chưa chạy trên Windows. Chưa đăng lên GitHub hoặc GitHub Pages.
