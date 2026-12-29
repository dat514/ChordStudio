# ChordStudio v2.6.8 — Continuous Grid

29/12/2026 · Windows 10/11 x64 · Changes since v2.6.7

## Tiếng Việt

- Sửa tận gốc lỗi khoảng trống lớn ở giữa bài: trước đây v2.6.7 buộc cả ô nhịp hoặc phân đoạn mới xuống hàng, làm bỏ phí các cột còn lại. Bây giờ phách được xếp liên tục theo thứ tự, chỉ xuống hàng khi đã đủ số cột. Chỉ hàng cuối bài có thể chưa đủ ô.
- Giữ mỗi phách thật đúng một ô, chiều rộng và chiều cao đồng đều. Không kéo giãn ô, chèn phách giả hoặc tạo hàng đệm ở ranh giới phân đoạn.
- Vạch đầu nhịp giữ nguyên phách được nhận diện. Dải Intro/Verse/Chorus bên trái thể hiện phân đoạn tại đầu hàng; nếu đoạn mới bắt đầu giữa hàng, nhãn màu nhỏ nằm ở đúng ô bắt đầu, bên dưới tên hợp âm. Trên màn hình hẹp, nhãn được rút gọn để không che chữ.
- Không thay đổi dữ liệu phân tích, thời gian phát, hợp âm gốc, chỉnh sửa, MIDI, N.C., ô giữ hợp âm hay tông gốc trong thư viện. Bài đã phân tích dùng ngay bố cục mới, không cần phân tích lại.
- Cập nhật README chính từ v2.6.7, giữ toàn bộ lịch sử cũ; đồng bộ hướng dẫn Việt/Anh, GitHub Pages, metadata, link tải, ảnh demo, phiên bản launcher và workflow Windows. Giữ nguyên favicon, Google Search Console, BingSiteAuth.xml, robots.txt và sitemap.

## English

- Fix the remaining row-end gaps inside a song. Every real beat is placed in a continuous row-major grid, independent of irregular bar lengths or section boundaries. Only the final row can be incomplete.
- Retain uniform cell dimensions, original downbeat positions, section ribbons and exact mid-row section markers. Do not invent beats or change timing, analysis results, edits, MIDI or library keys.
- Update existing bilingual documentation, website, screenshots, release metadata and Windows build workflow; preserve site verification files and historical changelog.

## Validation / Kiểm thử

- 2,440 continuous-layout cases checked 499,951 source cells, plus 240 prior grid cases. No interior empty slots, stretched cells or displaced beat/section indices.
- Reproduced the screenshot's 266-cell count and 65.22 BPM in a synthetic irregular timeline: v2.6.7 left 38 unused positions before the final row and 5 spacer rows; v2.6.8 left none.
- Five distinct audio inputs (two full-length files and three excerpts/previews) were decoded and analyzed using the offline DSP feature/beat routines, then tested with their original and irregular-downbeat stress timelines. These are not BTC/Beat This inference tests. Audio files are not bundled.
- Chromium: 80 layouts across 10 synthetic timelines and 5 audio-derived timelines plus irregular variants; 15,824 rendered cells; 2,512 active-cursor probes; maximum width/height spread 0.016/0.000 px; no interior holes, overlaps of section markers with chords/rests or JS errors.
- 63 Python tests passed. Existing workspace suite passed at six viewport sizes, with WAV/WebM playback controls, navigation, library and dialogs. Both website languages, nine preview tabs, theme switching and mobile layout passed.
- Windows x64 EXE cross-compiled from the updated Go launcher with verified app payload. Windows execution, actual affected audio, optional AI models and first-run setup are still unverified. Test on your Windows machine before publishing. No remote commit, release or Pages deployment was performed.
