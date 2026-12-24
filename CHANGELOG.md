# ChordStudio v2.4.0 — AI Engine & Workflow Update

**Compared with:** [v2.3.5 — Major Update](https://github.com/dat514/ChordStudio/releases/tag/v2.3.5) (`a6a0be0`).
**Release basis:** user-approved v2.3.13 TEST. Promoted to v2.4.0 for the official release; release filename is `ChordStudio_v2.4.0.exe`.

## English

### AI engines and installation
- Replace Low/Mid/Ultra chord modes with BTC (default, CPU) and ChordNet (alternative). Retire Chordino/Local chord detection, LV-Chordia and ChordFormer from new analysis. Preserve historical library labels and existing data; optional cleanup of managed ChordFormer files.
- Keep QM Vamp for tracked beats and built-in Local BPM for regular beat grids. Do not confuse rhythm tools with chord models.
- Restore BTC analysis and verification; install or reuse ChordNet's dedicated model environment. GPU choices are restricted to verified compatible devices, with CPU-first installation.
- Fix Sonic Annotator CSV option incompatibility and parse both filename-prefixed and filename-free output. Verify actual engine functionality before reporting readiness.
- Distinguish missing, partial, installed/unverified and ready; state-aware install/repair/verify/delete controls, green status dot, clear errors, and actual byte-based per-file progress. Show downloaded bytes without percentage if size is unknown. Separate cache/extract/prepare/verify phases.
- Display on-disk usage for each active chord model and QM Vamp, including Sonic Annotator and local Vamp install archives; total usage and separate retired-ULTRA usage. Protect other engine folders during deletion.

### Chord grid and song structure
- Preserve tracked beat timestamps and align barlines to downbeats rather than forcing every beat to a fixed tempo. Snap close chord boundaries without erasing genuine mid-bar chord changes; repeat only where needed and leave continuation cells blank.
- Follow individual beats with the cursor rather than holding it over multiple fast beats. Keep original timing for audio and export where applicable.
- Add estimated Intro, Verse, Chorus and numbered sections, with slim vertical color labels in the left margin and visual separation between sections. Structure labels are heuristic, not guaranteed ground truth.
- Refine spacing, colors, contrast and responsive light/dark interface.

### Library, playback and tools
- Display the actual analysis model for every saved song when known, with model-aware search and historical names for older entries.
- Add per-song three-dot actions for saving MP3, deleting entries and cleaning video cache, targeting the selected song rather than the current player. Confirm destructive actions; preserve exports outside managed data.
- Click cover art or video to play/pause without restarting playback; keep synchronization with the chord grid.
- Enable continuous drag-to-seek on the read-only Sound Analyzer Piano Roll and waveform, including during playback and after zoom/scroll. Note click still seeks to its start.

### YouTube
- Integrate song title/URL search and improve video/audio selection. Prefer playable combined formats, optionally mux adaptive audio/video with FFmpeg, or continue with audio-only analysis.
- Support updating yt-dlp/EJS and compatible JavaScript runtime tooling, with Deno setup when required.
- Detect playlist links in both UI and API; warn before any download, offer single-video selection when possible, reject playlist-only imports.
- Explain HTTP 403/no-format errors and direct users to the helper update or authorized local files. No guarantee that any particular video can be downloaded.

### Documentation and release
- Replace TEST release notes with release metadata; align UI version and web cache keys with 2.4.0.
- Update bilingual README, model setup, publishing guide, website, screenshots and SEO metadata to match the active engine set. Include the new beat-structure module in the Go launcher payload build manifest.
- Keep the existing Windows launcher and private runtime workflow; release is the small network-bootstrap EXE.

## Tiếng Việt

### Model và cài đặt
- Chỉ giữ **BTC (mặc định)** và **ChordNet**. Bỏ Low/Chordino, LV-Chordia và ChordFormer khỏi lựa chọn nhận diện hợp âm mới. Giữ dữ liệu bài cũ và tên model lịch sử; có dọn ChordFormer cũ theo xác nhận.
- QM Vamp và Local BPM tiếp tục đảm nhiệm dò nhịp; không phải model hợp âm.
- Nối lại BTC vào luồng phân tích và xác minh; thêm ChordNet với môi trường riêng. Chỉ chọn GPU khi runtime tương thích và đã xác minh thành công.
- Sửa lỗi tham số CSV của Sonic Annotator; đọc CSV có/không cột tên file.
- Trạng thái model rõ ràng, chấm xanh READY, nút cài/sửa/kiểm tra/xóa theo tình trạng. Hiện phần trăm tải dựa trên byte của file; nếu thiếu tổng dung lượng chỉ hiện số byte, không tạo phần trăm giả. Phân biệt cache, giải nén, cài và inference.
- Hiện dung lượng thực tế của BTC, ChordNet, QM Vamp (gồm Sonic Annotator và gói cài lưu cục bộ), tổng và phần ChordFormer cũ riêng.

### Bảng hợp âm
- Giữ mốc phách được dò, căn vạch đậm theo đầu ô nhịp; không ép nhịp thay đổi thành BPM cố định. Đặt hợp âm chính tại phách đầu khi phù hợp, giữ hợp âm chuyển giữa ô nhịp; ô giữ để trống.
- Con trỏ theo từng phách. Nhận diện cấu trúc bài hát ước lượng; nhãn Intro, Verse, Chorus dọc ngoài mép trái, có màu riêng và số thứ tự. Giao diện sáng sủa và thoáng hơn.

### Thư viện và playback
- Library hiện model đã dùng, tìm kiếm theo bài/model; menu ba chấm lưu MP3, xóa bài và dọn cache video đúng bài được chọn.
- Bấm ảnh bìa/video để phát hoặc tạm dừng đúng vị trí.
- Piano Roll và waveform giữ chuột kéo vạch phát liên tục, hỗ trợ khi đang phát hoặc tạm dừng, zoom/cuộn vẫn đúng thời gian. Click nốt vẫn tua tới đầu nốt.

### YouTube và tài liệu
- Cải thiện lựa chọn định dạng và fallback audio-only; cập nhật yt-dlp/EJS/Deno. Cảnh báo link playlist và chỉ phân tích một video; thông báo lỗi 403/không có format rõ ràng.
- Cập nhật README Việt/Anh, hướng dẫn engine, web GitHub Pages, ảnh minh họa, thông tin SEO và quy trình đóng gói. EXE bỏ nhãn TEST, nâng phiên bản lên v2.4.0.

## Known limitations / Giới hạn

- User approved the 2.3.13 TEST behavior. The small release EXE retains its launcher; Windows execution, real BTC/ChordNet inference, external YouTube downloads and GPU performance have not been independently verified in the packaging environment.
- BTC is CPU-only in the app. ChordNet GPU requires a compatible environment and verified inference. No automatic NVIDIA/AMD runtime installer or DirectML.
- Model weights, private Python, third-party plugins and user data are not bundled. First setup may require the network. Actual recognition and section-label accuracy vary by audio; screenshots use demo data.
- Source package is an application-source overlay for the existing repository, not a complete cloned history or native launcher source checkout. Keep upstream launcher, CI and existing licenses; use the documented build process.
