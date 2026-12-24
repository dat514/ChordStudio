<div align="center">
  <img src="docs/favicon.png" width="64" alt="ChordStudio logo">

# ChordStudio

**Free local-first AI chord detector, BPM & key analyzer for Windows.**

Dò hợp âm, BPM, key, phân tích sample và xuất MIDI cho FL Studio.

[![Download EXE](https://img.shields.io/badge/Download-Windows%20x64-24a886?style=for-the-badge)](https://github.com/dat514/ChordStudio/releases/download/v2.4.0/ChordStudio_v2.4.0.exe)
[![Release](https://img.shields.io/github/v/release/dat514/ChordStudio?style=for-the-badge)](https://github.com/dat514/ChordStudio/releases/latest)

[Website](https://dat514.github.io/ChordStudio/) · [English](README.en.md) · [Tiếng Việt](README.vi.md) · [Changelog](CHANGELOG.md)
</div>

![ChordStudio workspace with demo analysis data](docs/images/analysis-light.png)

## v2.4.0 — AI Engine & Workflow Update

- **BTC** is the default chord model; **ChordNet** is the alternative. QM Vamp and the built-in Local BPM remain separate rhythm tools. Low/Chordino, LV-Chordia and ChordFormer are retired from active chord analysis.
- Beat-aligned chord grid, clear barlines, estimated Intro/Verse/Chorus labels on the left margin, synchronized playback and continuous Piano Roll/waveform scrubbing.
- Searchable song library with actual analysis-model labels and per-song MP3 export/deletion. Click cover art or video to play/pause.
- State-aware model actions, actual per-file download percentage when total size is known, green ready indicator and disk usage for BTC, ChordNet and QM Vamp.
- Optional YouTube helper with single-video selection, playlist warnings, format fallback and clearer network errors.

Screenshots use demo data in the actual HTML interface; model accuracy and Windows GPU acceleration are not guaranteed.

## Quick start / Bắt đầu

1. Download [ChordStudio_v2.4.0.exe](https://github.com/dat514/ChordStudio/releases/download/v2.4.0/ChordStudio_v2.4.0.exe) for Windows 10/11 x64.
2. Select your storage folder on first launch. The small EXE downloads its private runtime if needed.
3. Open Settings; install or verify BTC or ChordNet. QM Vamp is optional for beat tracking. Local BPM is built in.
4. Import a local audio/video file; analyze and export MIDI. Optional YouTube imports require internet and permission to save the media.

Không cần xóa thư viện cũ. BTC/ChordNet chỉ được báo sẵn sàng sau khi xác minh. Các model cũ không bị tự động xóa khỏi ổ đĩa.

## Documentation

| Document | Purpose |
|---|---|
| [English](README.en.md) · [Tiếng Việt](README.vi.md) | Features and usage |
| [MODEL_SETUP.md](MODEL_SETUP.md) | Engines, storage, verification and GPU limitations |
| [CHANGELOG.md](CHANGELOG.md) | Changes since v2.3.5 |
| [PUBLISH.md](PUBLISH.md) | Windows build, GitHub Release and Pages |
| [Third-party notices](docs/THIRD_PARTY.md) | Upstream sources and distribution limitations |

## Build and publish

Use the existing upstream Go launcher and Windows build workflow. `python scripts/build_payload.py` includes all runtime files, including `beat_structure.py`. On the original repository run `Build-EXE.bat` or the **Build Windows EXE** workflow. See [PUBLISH.md](PUBLISH.md) for applying the source overlay and verifying the EXE. The supplied small release binary uses the same launcher as the approved test build; it is not an offline bundled-runtime build.

## Acknowledgements

ChordStudio by **dat514** is an independent project inspired by [ChordFlask](https://github.com/bkl2000/chordflask) and [Chordify](https://chordify.net/), developed with assistance from [ChatGPT](https://chatgpt.com/). Model credits: [BTC](https://github.com/jayg996/BTC-ISMIR19), [ChordNet / ChordMini](https://github.com/ptnghia-j/ChordMini), [Vamp plugins](https://vamp-plugins.org/). No affiliation or endorsement is implied. Review upstream model and dependency terms before use or redistribution.
