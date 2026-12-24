# ChordStudio v2.3.5 — changes since v2.2.3

## English

### New and improved
- Musical notation in the chord grid: quarter/eighth rests for full N.C. cells, N.C. for incomplete cells, blank chord continuations and a final double barline. Toggle notation; no audio/MIDI timing changes. N.C. does not imply silent audio.
- Uniform chord grid: every source beat/subdivision has an equal-sized cell; vertically aligned barlines, clean blank continuation cells, readable left-aligned chord names and a single playback cursor. Density automatically adapts to the available width (2/4/6 bars where space permits).
- Natural pulse mode holds the cursor on the first of up to several consecutive matching fast beats (typically two at 184 BPM, about 0.65 s). It may skip blank continuation cells, but never hides a chord change or barline. Every original beat mode visits all cells. No retiming or changes to MIDI/export data.
- Refreshed low-glare Light/Dark palette, theme transitions, vector navigation icons, custom sliders and symmetric played/unplayed waveforms.
- Integrated confirmation dialogs, model-install prompts, download progress, task notifications and detailed logs. Paste an engine folder path, discover and reuse existing models, or choose a dedicated download folder.
- YouTube title/URL search and optional authorized media import through yt-dlp; synchronized MP4 playback; export MP3 outside app data. Storage view shows managed file sizes and supports selective cleanup; external MP3 exports are preserved.
- Separate searchable chord catalog (200+ entries); current-song chord diagrams in the right panel; Pitch Calculator and Circle of Fifths arranged vertically.
- Sound Analyzer: CPU-based monophonic pitch detection, approximate polyphonic mode, key candidates, FL Studio/scientific octave labels, orange read-only pitch roll with pitch contours, hover note/Hz/cents, zoom, waveform, playback and seek. Single-note samples report pitch rather than an invented major/minor key.
- Three chord-quality choices: Low (Chordino / explicitly labeled Local fallback), Mid (LV-Chordia), Ultra (ChordFormer experimental adapter). Separate rhythm engine and CPU/GPU selection; optional engines are not installed automatically.
- Classic Windows-only application (HTML/CSS/JS + Python + Go); Rust/GPUI preview removed from the supported release path. One EXE with private runtime bootstrap or optional bundled-runtime build in GitHub Actions.
- Minimal bilingual website, Soft Light/Dark, favicon, release download, updated screenshots, bilingual README, acknowledgements and SEO metadata, canonical/hreflang, sitemap, Open Graph, structured data, search-friendly chord detection guide/FAQ, and Google/Bing publishing instructions.

### Limitations and verification
- Natural display is a visual grouping of matching beats, not a fixed delay or a guarantee of 0.5 s per step. Faster changes remain exact to the source analysis. Accuracy depends on the chord/beat analysis.
- Mid/Ultra have not been verified with real weights in this environment; Ultra is experimental. GPU support depends on compatible runtime and verified inference. No DirectML. YouTube live downloads and Windows EXE execution have not been verified here.
- The provided small EXE needs internet for the initial private Python runtime/dependencies if absent. The offline bundled build is available as a separate GitHub Actions option and requires verification on Windows. No model weights included in source or EXE.
- Screenshots use the running HTML UI with deterministic mock analysis data, not a Windows executable screenshot or a model accuracy benchmark. Website indexing/ranking is not guaranteed.

## Tiếng Việt

### Thay đổi từ v2.2.3
- Ký hiệu nhạc trong bảng: dấu lặng đen/đơn ở ô không có hợp âm đủ trường độ, N.C. ở ô ngắn, ô giữ để trống và vạch kết thúc. Có nút bật/tắt, không đổi thời gian audio/MIDI. N.C. không đồng nghĩa audio im lặng.
- Bảng hợp âm mới: mọi ô phách/phân phách đều nhau, vạch đầu ô nhịp thẳng hàng, tên hợp âm dễ đọc, các ô giữ để trống, con trỏ duy nhất. Tự điều chỉnh mật độ 2/4/6 ô nhịp theo chiều rộng.
- Nhịp tự nhiên giữ con trỏ ở đầu nhóm phách nhanh có cùng hợp âm (184 BPM thường giữ khoảng 0,65 giây). Có thể bỏ qua ô trống tiếp diễn, nhưng không bỏ qua lần đổi hợp âm/vạch ô nhịp. Chế độ từng phách gốc đi qua tất cả ô. Không sửa thời gian audio hoặc dữ liệu MIDI/xuất file.
- Màu Dark/Soft Light dịu mắt, animation theme, icon vector, slider tùy chỉnh, waveform phân màu đã phát/chưa phát.
- Hộp thoại xác nhận, thông báo cài model, tiến độ tải và log rõ ràng. Dán đường dẫn thư mục engine, tìm và dùng lại model cũ, hoặc chọn nơi tải mới.
- Tìm YouTube bằng tên hoặc URL; công cụ yt-dlp tùy chọn chỉ tải nội dung có quyền lưu. Phát MP4 đồng bộ hợp âm, xuất MP3 sang thư mục riêng. Xem dung lượng và dọn file nội bộ, không xóa MP3 đã xuất bên ngoài.
- Thư viện hợp âm độc lập có hơn 200 mục, tìm kiếm; cột bên phải hiển thị hợp âm của bài; Circle of Fifths bên dưới Pitch Calculator.
- Sound Analyzer: nhận diện cao độ đơn âm trên CPU, đa âm gần đúng, key dự kiến, piano roll màu cam chỉ đọc, đường pitch, hover tên nốt/Hz/cents, zoom, phát/tua và octave FL Studio. Sample một nốt trả về nốt gốc thay vì ép key trưởng/thứ.
- Ba chất lượng phân tích Low (Chordino/Local có nhãn rõ), Mid (LV-Chordia), Ultra (ChordFormer thử nghiệm). Chọn engine nhịp riêng và CPU/GPU; không tự tải tất cả model.
- Quay lại Classic Windows x64 (HTML/CSS/JS + Python + Go); bỏ Rust/GPUI khỏi bản phát hành hỗ trợ. Một EXE bootstrap hoặc build offline kèm runtime qua GitHub Actions.
- Website song ngữ tối giản, Soft Light/Dark, favicon, tải Latest Release, ảnh demo, README song ngữ, ghi công, SEO, sitemap, Open Graph, dữ liệu cấu trúc, hướng dẫn dò hợp âm và FAQ, hướng dẫn GitHub Pages/Google/Bing.

### Giới hạn
- Natural không ép mọi bước thành 0,5 giây. Hợp âm đổi nhanh phải chuyển theo thời gian phân tích.
- Mid/Ultra chưa kiểm thử inference với weights thật tại đây; Ultra thử nghiệm. GPU tùy runtime tương thích, chưa có DirectML. Chưa kiểm thử tải YouTube trực tiếp hoặc chạy EXE trên Windows.
- EXE nhỏ cần mạng lần đầu nếu chưa có runtime. Build offline là tùy chọn GitHub Actions cần kiểm thử trên Windows. Source và EXE không kèm model weights.
- Ảnh demo chụp giao diện HTML thật với dữ liệu kiểm thử mô phỏng; không phải benchmark độ chính xác hoặc ảnh EXE đang chạy trên Windows. SEO không bảo đảm thứ hạng tìm kiếm.
