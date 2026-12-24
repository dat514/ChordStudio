<div align="center">

# ChordStudio

**Chord recognition & music theory tools for producers.**

Dò hợp âm và công cụ nhạc lý dành cho producer.

[![Download EXE](https://img.shields.io/badge/Download%20Stable%20EXE-27865c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) [![Latest release](https://img.shields.io/badge/Latest%20release-465568?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest)

[Direct EXE / Tải trực tiếp](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) · [Latest release / Bản mới nhất](https://github.com/dat514/ChordStudio/releases/latest)

[![Latest version](https://img.shields.io/github/v/release/dat514/ChordStudio?label=version&style=flat-square&sort=semver)](https://github.com/dat514/ChordStudio/releases/latest) ![Windows x64](https://img.shields.io/badge/Windows-x64-52616b?style=flat-square) ![Local audio](https://img.shields.io/badge/audio-local-52616b?style=flat-square)

[![English](https://img.shields.io/badge/English-465568?style=for-the-badge)](README.en.md) [![Tiếng Việt](https://img.shields.io/badge/Ti%E1%BA%BFng%20Vi%E1%BB%87t-465568?style=for-the-badge)](README.vi.md)

</div>

<p align="center"><a href="https://dat514.github.io/ChordStudio/">Website / Trang giới thiệu</a> · <a href="README.en.md">English</a> · <a href="README.vi.md">Tiếng Việt</a></p>

![ChordStudio Classic v2.3.2 — demo](docs/images/analysis-dark.png)

ChordStudio is a local-first Windows chord, BPM and key analyzer with MIDI export, a searchable chord library, pitch tools and a read-only Sound Analyzer.

ChordStudio là ứng dụng Windows dò hợp âm, BPM, key và xuất MIDI, có thư viện hợp âm, công cụ nhạc lý và Sound Analyzer chỉ đọc.

![Classic Sound Analyzer — demo](docs/images/sound-dark.png)

**v2.3.2:** Low / Mid / Ultra quality modes, natural beat display, optional YouTube import, storage management and sample pitch visualization, smoother waveform and synchronized playback. Mid and Ultra need model inference verification; Ultra is experimental. See [model setup](MODEL_SETUP.md).

## Publish / Đăng website

[GitHub Pages, Google & Bing — hướng dẫn đầy đủ](PUBLISH.md). The static site is already in `docs/`; deploy from your default branch and `/docs`. No separate website archive needed.

## Acknowledgements / Ghi công

Inspired by [ChordFlask](https://github.com/bkl2000/chordflask) and [Chordify](https://chordify.net/), developed with assistance from [ChatGPT](https://chatgpt.com/). Independent project; not affiliated with these services. See the full English/Vietnamese READMEs for upstream credits and limitations.

## Native GPUI preview / Bản thử nghiệm native — Windows x64

[![Build Native GPUI](https://img.shields.io/badge/Build%20Native%20GPUI-Windows%20x64-465568?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/dat514/ChordStudio/actions/workflows/native-preview.yml)

The Rust/GPUI source preview now targets **Windows x64 only**. Open the workflow above and select **Run workflow → main → Run workflow**. No local Rust, Python or Visual Studio setup is needed for CI. If successful, download the native artifact and extract the full package (EXE, private Python runtime and backend). Native compilation and desktop testing are pending. [Build instructions](NATIVE.md).

Bản thử nghiệm Rust/GPUI hiện chỉ build **Windows x64**. Bấm nút trên để build bằng GitHub Actions; không cần chỉnh matrix hoặc cài công cụ trên máy. Tải artifact sau khi job thành công và giải nén toàn bộ gói. Chưa có binary GPUI đã được xác minh. Nút Download EXE phía trên và ảnh demo vẫn là bản Classic v2.3.2. Xem [hướng dẫn build](NATIVE.md).
