# ChordStudio v2.5.2 — Studio, Pitch & Storage Update

Cumulative update from v2.4.0, including the v2.5.0 beta and v2.5.1–2.5.2 hotfixes.

## New / Mới
- Restored LV-Chordia alongside BTC (default) and ChordNet. Added Beat This! final0 with optional experimental CASM.
- Added Basic Pitch ONNX for polyphonic notes and TorchCREPE full for monophonic pitch; DSP (YIN and harmonic dictionary) stays available.
- Read-only Melodyne-inspired pitch view with note blobs, pitch contours, Hz/cents, zoom, pan and DAW-style Space playback.
- Sound Analyzer now reports duration, note count, distinct pitches, peak/RMS dBFS and analysis sample rate even when no stable pitch is found. Short pitched one-shots receive duration-adaptive note filtering.
- Bilingual startup selector (English / Tiếng Việt) with saved language, ChordStudio branding and three launch modes.
- New Windows x64 Go launcher with private runtime bootstrap, consent, pinned SHA-256 verification and reuse of existing data/runtime. No system-wide Python installation intended; Internet is needed for first setup.
- Engine model guides explain strengths, limitations, suitable material and device support. Estimated download and installed sizes are displayed before installation.
- Settings → Storage shows total managed bytes, segmented usage bar, per-engine sizes, drive free space, runtime, application cache, song data, tools, profiles and logs. Refresh recalculates the inventory. Delete managed models or songs/video cache with confirmation; reused external folders are protected.
- Updated bilingual README, GitHub Pages, SEO, favicon links, app icon resources, source structure and Windows build workflow.

## Fixed / Sửa lỗi
- Fixed pip `option progress-bar: invalid choice: 'raw'` by selecting a progress mode supported by the installed pip; resume incomplete model environments.
- Replaced the compatibility-repacked launcher that Windows could refuse with a freshly compiled Windows x64 launcher.
- Passed application ICO to the native window and set ChordStudio AppUserModelID to address the Python icon issue; actual Windows taskbar icon still needs verification.
- Fixed Sound Analyzer API `name 'external_engines' is not defined` (affected both AI and DSP).
- Re-enable Sound Analyzer controls after failed requests; report actual AI/DSP method and visible fallback diagnostics.
- Refresh capability state after model installation/verification; no intended app restart required for refreshed engine availability.
- Improved short sample pitch detection and distinguish a genuine no-pitch result from a failed request. Do not invent major/minor keys for one note or silence.
- Addressed local-audio chord seek drift with normalized PCM playback/analysis timeline, single seek owner and stable score labels. Re-analyze older affected local tracks if needed.
- Improved bounded engine menus, state-aware install buttons, library search/export, playback controls and interface transitions.

## Setup / Cài đặt
- Windows 10/11 x64. Download `ChordStudio_v2.5.2.exe`, choose storage and approve private runtime setup if requested. Optional AI models are downloaded separately, not included in the EXE.
- Keep existing Models, runtime and library. Basic Pitch may request a separate legacy Python 3.10 runtime; other supported engines use isolated environments. WebView2 is experimental; standalone Edge/Chrome is recommended.
- Storage estimates are planning ranges including dependencies, not exact download sizes. The app does not scan the entire disk or delete arbitrary system files.

## Validation before publishing / Kiểm thử trước khi đăng
- 57 Python tests passed (including real local HTTP DSP requests, short pitched/silent samples, model install compatibility, and managed storage accounting).
- Chromium UI tests through a real HTTP bridge passed: D# 80 ms WAV, silence, storage Refresh after a file change. Test screenshots use synthetic audio and test storage files, not an AI accuracy benchmark.
- Windows x64 Go cross-build and embedded payload checks passed. This build is unsigned. No clean Windows installation, actual AI inference or WebView2 execution was available in the build environment. The user reported successful Basic Pitch package installation on the preceding hotfix, not a completed neural inference test.
- Retest the exact sample that previously failed and first-run bootstrap on a clean Windows PC before marking the release stable. If either fails, publish as a draft/prerelease or withhold publication.


---

# ChordStudio v2.5.0 — Studio & Pitch AI Update

Changes since **v2.4.0** (stable).

## AI engines

- Restore LV-Chordia alongside BTC (default) and ChordNet. Reuse compatible legacy MID installs; verify all five checkpoints and inference before marking Ready.
- Add Beat This! `final0` and optional experimental CASM post-processing for beat/downbeat tracking. Keep QM Vamp and the built-in Local BPM fallback.
- Add optional **Basic Pitch (ONNX)** for polyphonic note and pitch-bend recognition and **TorchCREPE full** for monophonic pitch tracking. Both are managed, CPU-based engines with isolated Python environments and inference verification. AI-first Sound Analyzer uses verified engines; DSP remains available and handles very low sub-bass. Model downloads are separate.

## Sound Analyzer

- Auto, monophonic and polyphonic analysis modes; AI-first or DSP preference. Report the actual method and fallback warnings.
- Pitch blobs and measured pitch contours in a read-only, Melodyne-inspired viewer. Root note, frequency, cents and candidate keys are distinct results. Do not force a major/minor key from one note or ambiguous FX.
- Raise sample limits to 600 seconds and 300 MiB, with analysis progress. Add zoom, pan, fit, custom sliders and scrollbars.
- Space controls the active sample, with DAW-style return to the last explicit seek point; no accidental song playback.

## Playback & score

- Address fractional beat boundaries, competing seeks, song switching, A–B loop interactions and decoder readiness. Keep one playback cursor and stable printed chord labels.
- Use the same normalized PCM audio timeline for local audio-only analysis and playback; retain original media for export. Existing songs may require reanalysis if their saved beat timing came from the old path. PCM cache consumes extra disk space.
- Preserve the square chord grid, vertical section strips, actual beat/downbeat timestamps and prominent barlines. Held cells stay blank while the live chord/piano display changes.
- Preserve sharp notation in FL Studio mode, chord labels, key and transposition. Section and key estimates still need musical review.

## Interface & desktop

- Redesigned workspace, compact transport, video play/pause overlay, fullscreen, larger live chord and persistent animated piano keys.
- Revised independent startup mode chooser (WebView2, Edge/Chrome app window or normal browser), app branding, favicon and Windows EXE icon. Improved WebView setup and fallback diagnostics.
- Four settings tabs; accessible custom dropdowns, bounded engine popovers, long path wrapping and protected deletion. Remove automatic artwork search; existing saved artwork remains.
- Lightweight UI transitions, pressed/hover states, responsive layouts and reduced-motion support. Playback markers use media time without delayed decorative animation.
- Update checker separates local version/channel from GitHub stable releases. Privately distributed builds are not GitHub releases.

## Source & documentation

- Application grouped under `app/`, bilingual GitHub Pages in `docs/`, guides in `guides/`, build helpers in `scripts/`, tests in `tests/`.
- Updated README, official v2.5.0 download target, favicon, feature descriptions and screenshots. Runtime paths inside the launcher payload remain compatible.
- Migration helper backs up superseded root source; preserve original Go launcher, GitHub Actions, licenses and user data.

## Validation and release notes

44 Python tests passed, including DSP audio, PCM normalization and mocked neural integration. Chromium tests covered real sample audio/video controls, seek boundaries, rapid seeks, library actions, responsive dialogs and pitch interaction using synthetic or fixture analysis data. These results are not an accuracy benchmark.

The Windows EXE is a compatibility repack of the verified v2.4.0 launcher, with a new payload, a small startup-mode dispatch patch and updated icon resources. No fresh Go build, signing or Windows/WebView2 validation was possible here. Optional AI installers and real inference still require Windows verification; DNS blocked package/model downloads. Source ZIP is a full application update overlay, **not a complete upstream Git clone**. No GitHub release has been uploaded. Publish only after testing the affected local audio files and verifying optional engines on the target PC.

---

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
