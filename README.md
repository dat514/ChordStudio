<div align="center">

# ChordStudio

**Chord recognition & music theory tools for producers.**

Dò hợp âm và công cụ nhạc lý dành cho producer.

[![Download EXE](https://img.shields.io/badge/Download%20EXE-27865c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) [![Latest release](https://img.shields.io/badge/Latest%20release-465568?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest)

[Direct EXE / Tải trực tiếp](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) · [Latest release / Bản mới nhất](https://github.com/dat514/ChordStudio/releases/latest)

[![Latest version](https://img.shields.io/github/v/release/dat514/ChordStudio?label=version&style=flat-square&sort=semver)](https://github.com/dat514/ChordStudio/releases/latest) ![Windows x64](https://img.shields.io/badge/Windows-x64-52616b?style=flat-square) ![Local audio](https://img.shields.io/badge/audio-local-52616b?style=flat-square)

[![English](https://img.shields.io/badge/English-465568?style=for-the-badge)](README.en.md) [![Tiếng Việt](https://img.shields.io/badge/Ti%E1%BA%BFng%20Vi%E1%BB%87t-465568?style=for-the-badge)](README.vi.md)

</div>

<p align="center">Windows 10/11 x64 · No manual Python installation / Không cần tự cài Python</p>

![ChordStudio workspace](docs/images/analysis-english.png)

## Documentation / Tài liệu

Choose a language below to expand the documentation on this page. You can also use the language buttons above to open a dedicated language version.

Chọn ngôn ngữ bên dưới để mở tài liệu ngay trên trang này, hoặc bấm nút ngôn ngữ ở đầu trang để đọc riêng một bản.

<details>
<summary><strong>English — Documentation</strong></summary>

ChordStudio analyzes music locally and displays chords on a synchronized beat grid. It is intended for producers who want to explore harmony, practice along with a track, and export editable MIDI to FL Studio or another DAW. Recognition is approximate; always check the result by ear.

## Quick start

1. Download [**ChordStudio.exe**](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe). If the direct link is unavailable, open [the latest release](https://github.com/dat514/ChordStudio/releases/latest) and select the Windows EXE from Assets.
2. Run the EXE and choose Desktop window or Browser. Desktop mode uses Edge or Chrome in a separate resizable app window.
3. For the small, network-bootstrap edition, approve the first-run download. ChordStudio downloads and verifies its own private Python runtime and installs the Local engine's dependencies. You do not need to install Python, edit PATH, or run commands. The optional bundled-runtime build skips this download for the Local engine.
4. Add an audio file, select an analysis engine and rhythm engine, and analyze. Optional engines can be installed from **Settings**.

Windows 10/11 x64 is the target. Internet is required for first-run setup in the small EXE, optional engine installation, online cover art and update checks. Local analysis and music theory tools work offline after setup. The Windows executable is unsigned; only run a copy obtained from a trusted publisher.

## Features

- Audio/video import, waveform and local song library; optional embedded or online cover art.
- Beat-synchronized chord grid, estimated key and tempo, editable chords, undo, loop, speed control, metronome and chord reference playback.
- FL Studio-style sharp note names, basic or extended chord display, transpose and capo, instrument diagrams and Piano Roll notes.
- Export MIDI chords and bass, CSV, JSON, and printable chord sheets (PDF via the browser's print dialog).
- English/Vietnamese interface with persistent language selection and Dark/Soft Light themes.
- Optional Chordino, QM Vamp and BTC AI, with setup, check, repair, local deletion and logs in Settings.
- Release notifications only; no automatic program replacement.

## Music tools

Open **Tools** to use the integrated Pitch Calculator and Circle of Fifths. The calculator accepts two notes and octaves, displays the signed semitone and cents difference, and gives FL Studio pitch instructions. For example, C4 → A#4 is +10 semitones (+1000 cents). The fifths wheel shows major and relative minor keys, key signatures and scales, including enharmonic FL Studio note names. You can switch tabs without resetting the selected song.

![Pitch Calculator and Circle of Fifths](docs/images/tools-dark.png)

## Which engine should I choose?

Chord and rhythm engines are separate. A READY status means an engine is installed; it does not mean every engine is active. Choose the engine for the next analysis, and inspect the label showing which engine produced the current results.

| Engine | Purpose | Suggested use |
| --- | --- | --- |
| Local | Built-in chord, key and tempo estimation | Quick first pass; constant-tempo EDM/remix |
| Chordino | Chord recognition (NNLS Chroma/Vamp) | Compare harmony on pop, ballad or instrument-rich recordings |
| Local BPM | Built-in tempo and beat grid | Constant-tempo tracks |
| QM Vamp | Beat tracking | Recordings whose tempo or beat alignment is harder to estimate |
| BTC AI | Transformer chord recognition (optional, CPU) | Compare with Chordino on ambiguous or complex harmony |

These are starting points, not accuracy rankings. BTC is optional; Chordino and Local can work without it. No vocal or stem separation is required.

<details>
<summary>More screenshots</summary>

### Soft Light

![Light theme](docs/images/analysis-light.png)

### Tools (Light theme)

![Music tools in Vietnamese](docs/images/tools-light.png)

### Engine and application settings

![Settings](docs/images/settings.png)

</details>

*Screenshots were captured from the running HTML interface in Chromium using a deterministic UI test fixture. They show sample analysis/engine states, not a real-song accuracy benchmark or a Windows EXE screenshot.*

## Data and privacy

On first launch, the app opens with Local analysis after its private Python runtime is ready. Optional engines are not installed automatically. In Settings > Model and engine folder, paste an absolute path (or browse), select **Use for downloads** for an empty dedicated folder, or **Find in folder / Find existing models** to discover and reuse a previous ChordStudio engine directory. Discovery is bounded to nearby known locations and the selected folder; it does not execute any discovered files. Only reuse files you trust. The existing engine root remains in place, and existing song data and the app runtime are unchanged. Reused external folders are protected against recursive deletion. The application stores its data in the previously selected app home or `%LOCALAPPDATA%\ChordStudio` for new users. Audio analysis runs locally. Online artwork sends song metadata only; update checks contact GitHub.

**Updating from a pre-2.2 folder-based version:** close the old app first. Back up the original `data` if migrating the music library. Paste the old application or `engines` folder in Settings and select **Find in folder**, then **Reuse**. Existing BTC environments can be reused in place if valid; if the environment is broken, repair or install the missing dependencies without moving the original model.

## Build and publish (maintainers)

The source archive is separate from the end-user EXE. It contains the web/Python/Go sources, tests, this documentation, demo screenshots and a GitHub Actions workflow. `.gitignore` excludes local music, model weights, downloaded engines, runtimes, virtual environments, binaries, logs and build archives. It does not remove files already tracked by Git.

### Windows build

Use the repository's **Actions → Build Windows EXE → Run workflow**. Select `offline: false` for a small first-run downloader, or `offline: true` to attempt a self-contained Local-engine build. Download the resulting Actions artifact and extract `ChordStudio.exe`. The offline workflow includes a runtime import smoke test. It does not automatically publish a Release.

For a developer's local Windows build, install Python 3.12 and Go, then run:

```bat
Build-EXE.bat
```

Or use `Build-EXE.bat --offline` to bundle the pinned runtime and Local engine dependencies. This is a developer requirement only, not an end-user requirement. Output: `dist/ChordStudio.exe`.

The runtime bootstrap uses the pinned Windows x64 archive of [Python Build Standalone](https://github.com/astral-sh/python-build-standalone) and verifies its SHA-256 before extraction. The offline build additionally needs dependency binaries and their redistribution notices; review the applicable upstream terms before publishing a bundled build.

### Release checklist

1. Change `version.json` and update the matching UI version/cache identifiers if needed.
2. Build and test the EXE on Windows, preferably on a clean machine without Python.
3. Push **source only** (including `.github`, `.gitignore`, the three READMEs and `docs/images`). Review `git status` before committing.
4. Create a stable [GitHub Release](https://github.com/dat514/ChordStudio/releases/new), using the matching tag (for this version, `v2.2.3`). Attach the executable with the exact asset name **`ChordStudio.exe`** on every release (rename the versioned build if necessary). This keeps the README direct-download URL working without editing the README for each release. No additional program files are required for the one-file bootstrap build.
5. App checks `https://api.github.com/repos/dat514/ChordStudio/releases/latest` and compares its `tag_name` with the embedded `version.json`. Users get a link to the Release when newer. There is no auto-download or auto-install of new versions.

## Tests and limitations

The automated checks cover synthetic chord recognition, BPM estimation, API/media/MIDI export, engine adapters, mocked Release responses, beat cursor, themes, languages, responsive layout and the new theory tab. Run backend tests with `python -m unittest discover -s tests -p "test_*.py"` (developer dependencies and Chromium/Playwright are required for UI tests).

The 2.2.3 small EXE was cross-compiled for Windows x64. Its first-run runtime download, actual Windows GUI launch, optional engine DLLs and BTC model inference have not been verified on Windows in the build environment. The offline-bundled workflow is provided but has not been run here. Chord estimates can be wrong; they are not a guarantee of transcription accuracy.

## Acknowledgements

ChordStudio was inspired by the following projects and tools:

- [ChordFlask](https://github.com/bkl2000/chordflask) by **bkl2000** — inspiration for local audio analysis and chord recognition workflows.
- [Chordify](https://chordify.net/) — inspiration for the synchronized chord playback and interactive chord visualization experience.
- [ChatGPT by OpenAI](https://chatgpt.com/) — AI-assisted development, implementation, debugging, UI design and documentation.

ChordStudio is an independent project and is not affiliated with or endorsed by these services or their developers.

Special thanks to the developers and maintainers of the underlying tools and libraries:

- [Chordino / NNLS Chroma](https://isophonics.net/nnls-chroma), [Sonic Annotator](https://github.com/sonic-visualiser/sonic-annotator), [QM Vamp Plugins](https://vamp-plugins.org/).
- [BTC-ISMIR19](https://github.com/jayg996/BTC-ISMIR19) — optional pretrained chord-recognition model; use subject to the authors' terms.
- [Python Build Standalone](https://github.com/astral-sh/python-build-standalone), NumPy, SciPy, imageio-ffmpeg and FFmpeg.
- [MusicBrainz](https://musicbrainz.org/) and [Cover Art Archive](https://coverartarchive.org/).

Third-party components remain subject to their own licenses. This source package does not assign a license on behalf of the project owner. See [third-party notes](docs/THIRD_PARTY.md).

</details>

<details>
<summary><strong>Tiếng Việt — Hướng dẫn sử dụng</strong></summary>

ChordStudio phân tích nhạc cục bộ và hiển thị hợp âm trên lưới đồng bộ từng phách. Công cụ hỗ trợ producer tra hòa thanh, luyện tập theo bài hát và xuất MIDI chỉnh sửa được trong FL Studio hoặc DAW khác. Kết quả nhận dạng là ước lượng; nên kiểm tra lại bằng tai.

## Bắt đầu sử dụng

1. Tải [**ChordStudio.exe**](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe). Nếu link trực tiếp chưa hoạt động, mở [bản phát hành mới nhất](https://github.com/dat514/ChordStudio/releases/latest) và chọn EXE Windows trong Assets.
2. Chạy EXE, chọn cửa sổ Desktop hoặc Browser. Desktop sử dụng cửa sổ Edge/Chrome riêng có thể kéo giãn.
3. Với bản EXE nhỏ, xác nhận tải thành phần ở lần mở đầu tiên. App tự tải, kiểm tra và chuẩn bị runtime Python riêng cùng thư viện cho Local engine. Người dùng không cần cài Python thủ công, chỉnh PATH hay dùng CMD. Bản đóng gói runtime (tùy chọn) không cần bước tải này để chạy Local.
4. Thêm bài nhạc, chọn engine hợp âm và engine dò nhịp rồi phân tích. Các engine bổ sung cài trong **Cài đặt**.

Hỗ trợ mục tiêu Windows 10/11 x64. Bản EXE nhỏ cần Internet lần đầu; cài engine bổ sung, tìm ảnh bìa online và check update cũng cần Internet. Sau setup, Local engine và công cụ nhạc lý dùng offline. EXE chưa ký số; chỉ chạy bản tải từ nhà phát hành mà bạn tin tưởng.

## Tính năng

- Import audio/video, waveform, thư viện bài hát local và tìm ảnh bìa tùy chọn.
- Lưới hợp âm đồng bộ từng phách, ước lượng BPM/key, sửa từng ô, Undo, loop, tốc độ phát, metronome và nghe hợp âm tham chiếu.
- Hiển thị dấu thăng kiểu FL Studio, hợp âm cơ bản hoặc mở rộng, transpose, capo, thế bấm nhạc cụ và nốt Piano Roll.
- Xuất MIDI chord/bass, CSV, JSON và in bảng hợp âm ra PDF qua chức năng in trình duyệt.
- Chuyển Tiếng Việt/English, Dark/Soft Light, lưu lựa chọn.
- Chordino, QM Vamp, BTC AI tùy chọn; quản lý cài đặt, kiểm tra, sửa, xóa local và log trong Settings.
- Thông báo bản phát hành mới từ GitHub, không tự ghi đè chương trình.

## Công cụ nhạc lý

Mở tab **Công cụ** để dùng Pitch Calculator và Circle of Fifths. Chọn hai nốt và octave để tính mức tăng/giảm semitone, cents và hướng dẫn chỉnh Pitch trong FL Studio. Ví dụ C4 → A#4 là +10 semitone (+1000 cents). Vòng tròn bậc 5 hiển thị giọng trưởng/thứ tương đối, dấu hóa, scale và tên nốt tương đương theo FL Studio. Chuyển tab không làm mất bài nhạc đang chọn.

![Pitch Calculator và Circle of Fifths](docs/images/tools-light.png)

## Nên chọn engine nào?

Engine hợp âm và engine nhịp độc lập. Trạng thái READY chỉ cho biết đã cài, không có nghĩa tất cả engine đang chạy cùng lúc. Chọn engine cho lần phân tích tiếp theo và xem dòng ghi engine đã thực sự phân tích bài hiện tại.

| Engine | Chức năng | Gợi ý sử dụng |
| --- | --- | --- |
| Local | Dò hợp âm, key, tempo tích hợp | Kiểm tra nhanh, EDM/remix tempo cố định |
| Chordino | Nhận dạng hợp âm qua NNLS Chroma/Vamp | Đối chiếu hòa thanh nhạc pop, ballad, nhạc nhiều nhạc cụ |
| Local BPM | Dò tempo và lưới phách tích hợp | Bài có tempo cố định |
| QM Vamp | Beat tracking | Bài khó căn nhịp hoặc tempo |
| BTC AI | Nhận dạng hợp âm Transformer, tùy chọn CPU | Đối chiếu khi hòa thanh khó hoặc Chordino chưa ổn |

Đây là cấu hình gợi ý, không phải bảng xếp hạng độ chính xác. BTC không bắt buộc nếu Local/Chordino đã đáp ứng. Không cần tách vocal hoặc stems.

<details>
<summary>Xem thêm ảnh demo</summary>

### Soft Light

![Light Mode](docs/images/analysis-light.png)

### Công cụ trong Dark Mode

![Công cụ nhạc lý](docs/images/tools-dark.png)

### Cài đặt engine và ứng dụng

![Settings](docs/images/settings.png)

</details>

*Ảnh chụp từ giao diện HTML chạy thật trên Chromium bằng dữ liệu test UI cố định; trạng thái bài nhạc và engine trong ảnh chỉ để minh họa, không phải kết quả benchmark nhạc thật hoặc ảnh chụp EXE Windows.*

## Dữ liệu và quyền riêng tư

Lần đầu mở EXE, app vào giao diện sau khi runtime Python riêng sẵn sàng. Không tự cài engine bổ sung. Trong **Cài đặt > Thư mục model và engine**, dán đường dẫn tuyệt đối hoặc duyệt, chọn **Dùng để tải mới** cho thư mục riêng còn trống, hoặc **Tìm trong thư mục / Tự tìm model cũ** để phát hiện và kết nối lại thư mục engine ChordStudio cũ. Tìm kiếm giới hạn ở vị trí quen thuộc và thư mục được chỉ định, không chạy file tìm thấy. Chỉ dùng lại nguồn tin cậy. Không di chuyển model, không đổi thư viện nhạc hay runtime; thư mục ngoài dùng lại được bảo vệ khỏi thao tác xóa đệ quy. Dữ liệu app giữ vị trí đã chọn trước đó hoặc `%LOCALAPPDATA%\ChordStudio` đối với người dùng mới. Audio phân tích local; ảnh bìa online chỉ gửi metadata, check update liên hệ GitHub.

**Nâng cấp từ bản cũ trước 2.2:** tắt app cũ. Sao lưu `data` nếu muốn chuyển thư viện nhạc. Dán đường dẫn thư mục app hoặc `engines` cũ vào Settings, chọn **Tìm trong thư mục**, rồi **Dùng lại**. Có thể dùng lại môi trường BTC còn hợp lệ ngay tại chỗ; nếu hỏng thì sửa/cài dependency còn thiếu, không di chuyển model gốc.

## Build và phát hành (dành cho người phát triển)

Gói source và EXE cho người dùng được tách riêng. Source gồm mã web/Python/Go, test, tài liệu, ảnh demo và workflow GitHub Actions. `.gitignore` loại trừ nhạc cá nhân, model weights, engine tải về, runtime, môi trường Python, binary, log và file build. File đã được Git theo dõi trước đó không tự biến mất khi thêm `.gitignore`.

### Build Windows

Vào **Actions → Build Windows EXE → Run workflow**. Chọn `offline: false` để tạo EXE nhỏ tự tải runtime lần đầu, hoặc `offline: true` để thử build EXE có sẵn runtime cho Local engine. Tải artifact của workflow và giải nén lấy `ChordStudio.exe`. Workflow offline có bước kiểm tra import runtime trên Windows, không tự đăng Release.

Nếu build trực tiếp trên Windows, lập trình viên cần Python 3.12 và Go, chạy:

```bat
Build-EXE.bat
```

Hoặc `Build-EXE.bat --offline` để đóng gói runtime và thư viện Local. Đây là yêu cầu khi build, không phải yêu cầu của người tải EXE. File kết quả: `dist/ChordStudio.exe`.

Bộ bootstrap dùng [Python Build Standalone](https://github.com/astral-sh/python-build-standalone) x64 được cố định phiên bản, kiểm tra SHA-256 trước khi giải nén. Trước khi phát hành bản offline nhúng dependency, cần kiểm tra điều khoản phân phối và các thông báo bản quyền của bên thứ ba.

### Các bước đăng Release

1. Sửa `version.json` và các nhãn version/cache giao diện nếu cần.
2. Build và test trên Windows, tốt nhất bằng máy sạch chưa cài Python.
3. Push **mã nguồn** (bao gồm `.github`, `.gitignore`, ba README và `docs/images`). Kiểm tra `git status` trước commit.
4. Tạo [GitHub Release](https://github.com/dat514/ChordStudio/releases/new) ổn định với tag trùng version, ví dụ `v2.2.3`. Đính kèm EXE với tên asset cố định **`ChordStudio.exe`** trong mọi Release (đổi tên file build có số phiên bản nếu cần). Nhờ vậy nút tải trực tiếp trong README luôn trỏ đến bản mới nhất mà không phải sửa README. Bản bootstrap một file không cần thêm file chương trình khác.
5. App đối chiếu `tag_name` từ `https://api.github.com/repos/dat514/ChordStudio/releases/latest` với `version.json` nhúng trong EXE. Khi có phiên bản mới, app đưa link Release; không tự tải/cài bản cập nhật.

## Kiểm thử và giới hạn

Các test tự động kiểm tra hợp âm/BPM tổng hợp, API, media, MIDI, adapter engine, phản hồi Release mô phỏng, con trỏ phách, theme, ngôn ngữ, responsive và tab công cụ mới. Lệnh test cho lập trình viên: `python -m unittest discover -s tests -p "test_*.py"` (cần dependency dev và Chromium/Playwright cho UI).

EXE nhỏ v2.2.3 đã cross-compile cho Windows x64. Chưa xác nhận được quá trình tải runtime lần đầu, mở EXE, DLL engine và inference BTC thật trên Windows trong môi trường build hiện tại. Workflow đóng gói offline cũng chưa chạy ở đây. Không cam kết hợp âm chính xác tuyệt đối.

## Ghi công (Acknowledgements)

ChordStudio được lấy cảm hứng từ các dự án và công cụ sau:

- [ChordFlask](https://github.com/bkl2000/chordflask) của **bkl2000** — nguồn cảm hứng cho quy trình phân tích âm thanh cục bộ và nhận dạng hợp âm.
- [Chordify](https://chordify.net/) — nguồn cảm hứng cho trải nghiệm hiển thị hợp âm tương tác và đồng bộ hợp âm theo nhạc.
- [ChatGPT của OpenAI](https://chatgpt.com/) — hỗ trợ phát triển, viết mã, sửa lỗi, thiết kế giao diện và tài liệu dự án.

ChordStudio là dự án độc lập, không liên kết chính thức hoặc được bảo trợ bởi các dịch vụ hay nhà phát triển trên.

Xin cảm ơn các tác giả và đội ngũ duy trì những công cụ, thư viện nền tảng:

- [Chordino / NNLS Chroma](https://isophonics.net/nnls-chroma), [Sonic Annotator](https://github.com/sonic-visualiser/sonic-annotator), [QM Vamp Plugins](https://vamp-plugins.org/).
- [BTC-ISMIR19](https://github.com/jayg996/BTC-ISMIR19) — model tùy chọn, sử dụng theo điều khoản của tác giả.
- [Python Build Standalone](https://github.com/astral-sh/python-build-standalone), NumPy, SciPy, imageio-ffmpeg, FFmpeg.
- [MusicBrainz](https://musicbrainz.org/), [Cover Art Archive](https://coverartarchive.org/).

Các thành phần bên thứ ba giữ nguyên giấy phép của chúng. Gói mã nguồn này không tự gán license thay chủ dự án. Xem [ghi chú thành phần bên thứ ba](docs/THIRD_PARTY.md).

</details>

---

[English full page](README.en.md) · [Bản tiếng Việt đầy đủ](README.vi.md) · [Latest release](https://github.com/dat514/ChordStudio/releases/latest)
