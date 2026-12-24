<div align="center">

# ChordStudio

<img src="docs/favicon.png" alt="ChordStudio logo" width="64" height="64">

**Free chord detector for Windows · BPM, key, MIDI and sample pitch.**

App dò hợp âm tự động, phân tích sample và xuất MIDI cho FL Studio.

[![Download EXE](https://img.shields.io/badge/Download%20EXE-27865c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) [![Latest release](https://img.shields.io/badge/Latest%20release-465568?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest)

[Direct EXE / Tải trực tiếp](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) · [Latest release / Bản mới nhất](https://github.com/dat514/ChordStudio/releases/latest)

[![Latest version](https://img.shields.io/github/v/release/dat514/ChordStudio?label=version&style=flat-square&sort=semver)](https://github.com/dat514/ChordStudio/releases/latest) ![Windows x64](https://img.shields.io/badge/Windows-x64-52616b?style=flat-square) ![Local audio](https://img.shields.io/badge/audio-local-52616b?style=flat-square)

[![English](https://img.shields.io/badge/English-465568?style=for-the-badge)](README.en.md) [![Tiếng Việt](https://img.shields.io/badge/Ti%E1%BA%BFng%20Vi%E1%BB%87t-465568?style=for-the-badge)](README.vi.md)

</div>

<p align="center"><a href="https://dat514.github.io/ChordStudio/">Website / Trang giới thiệu</a> · <a href="README.en.md">English</a> · <a href="README.vi.md">Tiếng Việt</a></p>

![ChordStudio](docs/images/analysis-dark.png)

ChordStudio by dat514 is a free, local-first Windows chord, BPM and key analyzer with MIDI export, a searchable chord library, pitch tools and a read-only Sound Analyzer.

ChordStudio của dat514 là ứng dụng Windows miễn phí dò hợp âm, BPM, key và xuất MIDI, có thư viện hợp âm, công cụ nhạc lý và Sound Analyzer chỉ đọc.

![Sound Analyzer](docs/images/sound-dark.png)

**v2.3.5:** Uniform beat grid with aligned barlines, equal cells, optional rest notation and final barline, and natural playback cursor. Windows-only single-EXE workflow, updated site and branding. Retains Low / Mid / Ultra quality modes, natural beat display, optional YouTube import, storage management and sample pitch visualization, smoother waveform and synchronized playback. Mid and Ultra need model inference verification; Ultra is experimental. See [model setup](MODEL_SETUP.md). [Full changelog since v2.2.3](CHANGELOG.md).

## Publish / Đăng website

[GitHub Pages, Google & Bing — hướng dẫn đầy đủ](PUBLISH.md). The static site is already in `docs/`; deploy from your default branch and `/docs`. No separate website archive needed.

## Acknowledgements / Ghi công

Inspired by [ChordFlask](https://github.com/bkl2000/chordflask) and [Chordify](https://chordify.net/), developed with assistance from [ChatGPT](https://chatgpt.com/). Independent project; not affiliated with these services. See the full English/Vietnamese READMEs for upstream credits and limitations.

## Build Windows x64 / Build EXE

[![Build Windows EXE](https://img.shields.io/badge/Build-Windows%20EXE-356a63?logo=githubactions&logoColor=white)](https://github.com/dat514/ChordStudio/actions/workflows/windows-build.yml)

Windows 10/11 x64. One `ChordStudio.exe`; Go launcher, local Python backend and HTML/CSS/JS desktop workspace. No manual Python installation. In Actions, select **Build Windows EXE → Run workflow → offline: true** for the bundled-runtime build, or `false` for the smaller first-run downloader. Extract the single EXE from the Actions artifact; test it on Windows before release. [Publishing and SEO guide](PUBLISH.md).
