<div align="center">

# ChordStudio

**Dò hợp âm, luyện tập và công cụ nhạc lý dành cho producer.**

[![Tải EXE](https://img.shields.io/badge/T%E1%BA%A3i%20EXE-27865c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) [![Bản mới nhất](https://img.shields.io/badge/B%E1%BA%A3n%20m%E1%BB%9Bi%20nh%E1%BA%A5t-465568?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest)

[Tải EXE trực tiếp](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) · [Ghi chú phát hành / file khác](https://github.com/dat514/ChordStudio/releases/latest)

[![Latest version](https://img.shields.io/github/v/release/dat514/ChordStudio?label=version&style=flat-square&sort=semver)](https://github.com/dat514/ChordStudio/releases/latest) ![Windows x64](https://img.shields.io/badge/Windows-x64-52616b?style=flat-square) ![Local audio](https://img.shields.io/badge/audio-local-52616b?style=flat-square)

[English](README.en.md) · **Tiếng Việt** · [README song ngữ](README.md)

</div>

ChordStudio phân tích nhạc cục bộ và hiển thị hợp âm trên lưới đồng bộ từng phách. Công cụ hỗ trợ producer tra hòa thanh, luyện tập theo bài hát và xuất MIDI chỉnh sửa được trong FL Studio hoặc DAW khác. Kết quả nhận dạng là ước lượng; nên kiểm tra lại bằng tai.

![Giao diện phân tích](docs/images/analysis-dark.png)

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
- Ba chế độ hợp âm Low/Mid/Ultra, QM Vamp dò nhịp riêng; cài đặt tùy chọn, xác nhận và log trực quan trong Settings.
- Thông báo bản phát hành mới từ GitHub, không tự ghi đè chương trình.

## Công cụ nhạc lý

Mở tab **Công cụ** để dùng Pitch Calculator và Circle of Fifths. Chọn hai nốt và octave để tính mức tăng/giảm semitone, cents và hướng dẫn chỉnh Pitch trong FL Studio. Ví dụ C4 → A#4 là +10 semitone (+1000 cents). Vòng tròn bậc 5 hiển thị giọng trưởng/thứ tương đối, dấu hóa, scale và tên nốt tương đương theo FL Studio. Chuyển tab không làm mất bài nhạc đang chọn.

![Pitch Calculator và Circle of Fifths](docs/images/tools-light.png)

## Nên chọn engine nào?

Engine hợp âm và engine nhịp độc lập. Trạng thái READY chỉ cho biết đã cài, không có nghĩa tất cả engine đang chạy cùng lúc. Chọn engine cho lần phân tích tiếp theo và xem dòng ghi engine đã thực sự phân tích bài hiện tại.

| Chế độ | Engine | Ghi chú |
| --- | --- | --- |
| Low | Chordino hoặc Local | CPU, nhẹ; hiển thị rõ engine thực tế |
| Mid | LV-Chordia | Model PyTorch tùy chọn, cài và kiểm tra inference |
| Ultra | ChordFormer | Adapter thử nghiệm, cần source và 5 checkpoint tin cậy |
| Nhịp | Local BPM / QM Vamp | Dò nhịp độc lập, không phải model hợp âm thứ tư |

GPU chỉ được sử dụng khi môi trường model đã vượt qua kiểm tra inference. NVIDIA cần CUDA; AMD cần PyTorch ROCm tương thích. Chưa tích hợp DirectML. CPU là lựa chọn nền tảng. Xem [hướng dẫn model](MODEL_SETUP.md). BTC cũ được giữ để tương thích dữ liệu/API, không còn là lựa chọn chất lượng hiển thị.

## Sound Analyzer

Waveform mới đối xứng, phân màu đoạn đã phát/chưa phát và có con trỏ trực tiếp. Sound Analyzer có Play/Pause, bấm nốt hoặc thước thời gian để tua, con trỏ đồng bộ và tô sáng nốt đang phát.

Kéo thả sample, xem key ứng viên, nốt, Hz, cents, waveform và piano roll màu cam chỉ đọc. Rê chuột để xem từng nốt, bấm để tua, đổi octave FL Studio/Scientific và zoom. Sample một nốt không bị gán bừa key trưởng/thứ. Chế độ đơn âm phù hợp bass, lead, vocal; đa âm là ước lượng, không tách nhạc cụ. Tối đa 64 MB / 120 giây, chạy CPU không tải thêm model.

![Classic Sound Analyzer — demo](docs/images/sound-dark.png)

## Video và dung lượng

Tìm kiếm YouTube theo tên hoặc dán link từ sidebar, cài yt-dlp nếu cần, chỉ tải nội dung có quyền lưu. Video phát cùng timeline hợp âm. Có thể xuất MP3 sang thư mục riêng; mục dung lượng/xóa dữ liệu chỉ xử lý file nội bộ do app quản lý. Chế độ nhịp tự nhiên gộp phách nhanh cùng hợp âm mà không đổi nhạc hoặc MIDI.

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

**Nâng cấp từ bản cũ trước 2.2:** tắt app cũ. Sao lưu `data` nếu muốn chuyển thư viện nhạc. Dán đường dẫn thư mục app hoặc `engines` cũ vào Settings, chọn **Tìm trong thư mục**, rồi **Dùng lại**. Thư mục model cũ được giữ nguyên. BTC không còn là lựa chọn phân tích hiển thị và không bị xóa tự động.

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
4. Tạo [GitHub Release](https://github.com/dat514/ChordStudio/releases/new) ổn định với tag trùng version, ví dụ `v2.3.2`. Đính kèm EXE với tên asset cố định **`ChordStudio.exe`** trong mọi Release (đổi tên file build có số phiên bản nếu cần). Nhờ vậy nút tải trực tiếp trong README luôn trỏ đến bản mới nhất mà không phải sửa README. Bản bootstrap một file không cần thêm file chương trình khác.
5. App đối chiếu `tag_name` từ `https://api.github.com/repos/dat514/ChordStudio/releases/latest` với `version.json` nhúng trong EXE. Khi có phiên bản mới, app đưa link Release; không tự tải/cài bản cập nhật.

## Kiểm thử và giới hạn

Các test tự động kiểm tra hợp âm/BPM tổng hợp, API, media, MIDI, adapter engine, phản hồi Release mô phỏng, con trỏ phách, theme, ngôn ngữ, responsive và tab công cụ mới. Lệnh test cho lập trình viên: `python -m unittest discover -s tests -p "test_*.py"` (cần dependency dev và Chromium/Playwright cho UI).

EXE nhỏ v2.3.2 đã cross-compile Windows x64. Chưa chạy trực tiếp trên Windows, chưa kiểm thử tải runtime, Vamp DLL, kết nối YouTube thật hay inference Mid/Ultra thật. Adapter Ultra thử nghiệm, cần tự chuẩn bị source/checkpoint. Chưa chuyển sang Rust/GPUI. Không cam kết độ chính xác tuyệt đối.

## Ghi công (Acknowledgements)

ChordStudio được lấy cảm hứng từ các dự án và công cụ sau:

- [ChordFlask](https://github.com/bkl2000/chordflask) của **bkl2000** — nguồn cảm hứng cho quy trình phân tích âm thanh cục bộ và nhận dạng hợp âm.
- [Chordify](https://chordify.net/) — nguồn cảm hứng cho trải nghiệm hiển thị hợp âm tương tác và đồng bộ hợp âm theo nhạc.
- [ChatGPT của OpenAI](https://chatgpt.com/) — hỗ trợ phát triển, viết mã, sửa lỗi, thiết kế giao diện và tài liệu dự án.

ChordStudio là dự án độc lập, không liên kết chính thức hoặc được bảo trợ bởi các dịch vụ hay nhà phát triển trên.

Xin cảm ơn các tác giả và đội ngũ duy trì những công cụ, thư viện nền tảng:

- [Chordino / NNLS Chroma](https://isophonics.net/nnls-chroma), [Sonic Annotator](https://github.com/sonic-visualiser/sonic-annotator), [QM Vamp Plugins](https://vamp-plugins.org/).
- [LV-Chordia](https://github.com/openmirlab/lv-chordia), [ChordFormer](https://github.com/mwaseemrandhawa/ChordFormer) — các model nghiên cứu upstream.
- [BTC-ISMIR19](https://github.com/jayg996/BTC-ISMIR19) — model tùy chọn, sử dụng theo điều khoản của tác giả.
- [Python Build Standalone](https://github.com/astral-sh/python-build-standalone), NumPy, SciPy, imageio-ffmpeg, FFmpeg.
- [MusicBrainz](https://musicbrainz.org/), [Cover Art Archive](https://coverartarchive.org/).

Các thành phần bên thứ ba giữ nguyên giấy phép của chúng. Gói mã nguồn này không tự gán license thay chủ dự án. Xem [ghi chú thành phần bên thứ ba](docs/THIRD_PARTY.md).

---

[English](README.en.md) · [Tiếng Việt](README.vi.md) · [Trang chính](README.md)


[Publish GitHub Pages / Hướng dẫn đăng Google và Bing](PUBLISH.md). Website source is included in `docs/`.

## Bản thử nghiệm Rust/GPUI — Windows x64 (chưa xác minh build)

[![Build Native GPUI](https://img.shields.io/badge/Build%20Native%20GPUI-Windows%20x64-465568?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/dat514/ChordStudio/actions/workflows/native-preview.yml)

Bản giao diện desktop Rust/GPUI mới chỉ nhắm đến Windows x64. Push toàn bộ source lên nhánh mặc định, vào **Actions → Build Native GPUI Preview (Windows x64) → Run workflow**. Workflow đã cấu hình sẵn Windows, không cần sửa matrix hay cài Rust/Python/Visual Studio trên máy. Tải artifact khi job thành công, giải nén toàn bộ gói. Nếu đóng gói thành công, runtime Python riêng đã có sẵn; người dùng không cần tự cài Python. Bản native chưa phải một EXE độc lập duy nhất.

Chưa xác minh biên dịch GPUI, chạy thử trên desktop hay chụp ảnh native thật. Các ảnh demo và nút Download EXE phía trên vẫn là bản Classic v2.3.2. Một số tính năng nâng cao còn nằm ở Classic. Xem [NATIVE.md](NATIVE.md) để biết phạm vi và cách build.
