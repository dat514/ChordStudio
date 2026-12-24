<div align="center">

# ChordStudio

**Audio chord recognition, practice and music theory tools for producers.**

[![Download EXE](https://img.shields.io/badge/Download%20Stable%20EXE-27865c?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) [![Latest release](https://img.shields.io/badge/Latest%20release-465568?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dat514/ChordStudio/releases/latest)

[Direct EXE download](https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe) · [Release notes / other assets](https://github.com/dat514/ChordStudio/releases/latest)

[![Latest version](https://img.shields.io/github/v/release/dat514/ChordStudio?label=version&style=flat-square&sort=semver)](https://github.com/dat514/ChordStudio/releases/latest) ![Windows x64](https://img.shields.io/badge/Windows-x64-52616b?style=flat-square) ![Local audio](https://img.shields.io/badge/audio-local-52616b?style=flat-square)

[Website](https://dat514.github.io/ChordStudio/) · **English** · [Tiếng Việt](README.vi.md) · [Bilingual README](README.md)

</div>

ChordStudio analyzes music locally and displays chords on a synchronized beat grid. It is intended for producers who want to explore harmony, practice along with a track, and export editable MIDI to FL Studio or another DAW. Recognition is approximate; always check the result by ear.

![ChordStudio analysis workspace](docs/images/analysis-english.png)

## Quick start — Classic v2.3.2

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
- Three chord quality choices (Low, Mid, Ultra); independent QM Vamp beat tracking; optional installs, verification, visible prompts and logs.
- Release notifications only; no automatic program replacement.

## Music tools

Open **Tools** to use the integrated Pitch Calculator and Circle of Fifths. The calculator accepts two notes and octaves, displays the signed semitone and cents difference, and gives FL Studio pitch instructions. For example, C4 → A#4 is +10 semitones (+1000 cents). The fifths wheel shows major and relative minor keys, key signatures and scales, including enharmonic FL Studio note names. You can switch tabs without resetting the selected song.

![Pitch Calculator and Circle of Fifths](docs/images/tools-dark.png)

## Which engine should I choose?

Chord and rhythm engines are separate. A READY status means an engine is installed; it does not mean every engine is active. Choose the engine for the next analysis, and inspect the label showing which engine produced the current results.

| Mode | Engine | Notes |
| --- | --- | --- |
| Low | Chordino or built-in local | CPU; built-in fallback is explicitly labeled |
| Mid | LV-Chordia | Optional PyTorch model, install then verify inference |
| Ultra | ChordFormer | Experimental adapter; trusted upstream source and five checkpoints required |
| Rhythm | Local BPM / QM Vamp | Separate beat tracking, not a fourth chord model |

CPU is the baseline. GPU is optional and only enabled for devices that pass model inference verification. CUDA (NVIDIA) or ROCm (supported AMD environments) requires a compatible user-prepared PyTorch build. DirectML is not implemented. See [model setup](MODEL_SETUP.md). BTC is retained only for old data/API compatibility, not as a visible quality mode.

## Sound Analyzer

The waveform uses a shared, symmetric peak renderer with played/unplayed colors and a live cursor. The sample player supports Play/Pause, note and time-ruler seeking, a synchronized playhead, and highlights currently sounding notes.

Drag a sample into **Sound Analyzer**. It estimates pitches, note segments and candidate keys, with an orange read-only piano roll, hover details, waveform, zoom and playback. Single notes show pitch, Hz and cents rather than a fabricated major/minor key. Monophonic mode is recommended for bass, lead and vocals; polyphonic mode is approximate and does not isolate instruments. Max 64 MB / 120 seconds. No additional AI model is needed.

![Classic Sound Analyzer — demo](docs/images/sound-dark.png)

## Media and storage

Search YouTube by title or paste a link using the sidebar, optionally install yt-dlp and import authorized audio/video. Video playback shares the chord timeline; export an MP3 to a separate chosen folder. The storage panel shows managed media sizes and can clean selected internal items without deleting external exports. Natural beat display groups unchanged fast beats without retiming audio or exported MIDI.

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

**Updating from a pre-2.2 folder-based version:** close the old app first. Back up the original `data` if migrating the music library. Paste the old application or `engines` folder in Settings and select **Find in folder**, then **Reuse**. Existing engine folders are kept in place. Old BTC models are no longer a visible analysis choice; they are not automatically deleted.

## Build and publish (maintainers)

The source archive is separate from the end-user EXE. It contains the web/Python/Go sources, tests, this documentation, demo screenshots and a GitHub Actions workflow. `.gitignore` excludes local music, model weights, downloaded engines, runtimes, virtual environments, binaries, logs and build archives. It does not remove files already tracked by Git.

### Windows build — Classic — Classic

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
4. Create a stable [GitHub Release](https://github.com/dat514/ChordStudio/releases/new), using the matching tag (for this version, `v2.3.2`). Attach the executable with the exact asset name **`ChordStudio.exe`** on every release (rename the versioned build if necessary). This keeps the README direct-download URL working without editing the README for each release. No additional program files are required for the one-file bootstrap build.
5. App checks `https://api.github.com/repos/dat514/ChordStudio/releases/latest` and compares its `tag_name` with the embedded `version.json`. Users get a link to the Release when newer. There is no auto-download or auto-install of new versions.

## Tests and limitations

The automated checks cover synthetic chord recognition, BPM estimation, API/media/MIDI export, engine adapters, mocked Release responses, beat cursor, themes, languages, responsive layout and the new theory tab. Run backend tests with `python -m unittest discover -s tests -p "test_*.py"` (developer dependencies and Chromium/Playwright are required for UI tests).

The 2.3.2 small EXE was cross-compiled for Windows x64. Real Windows startup, runtime download, Vamp DLLs, YouTube service access and real Mid/Ultra inference have not been verified here. CPU/GPU adapter tests are mocked. Ultra is experimental and requires a separately prepared source/checkpoint environment. No accuracy guarantee. The app is not a native Rust/GPUI rewrite.

## Acknowledgements

ChordStudio was inspired by the following projects and tools:

- [ChordFlask](https://github.com/bkl2000/chordflask) by **bkl2000** — inspiration for local audio analysis and chord recognition workflows.
- [Chordify](https://chordify.net/) — inspiration for the synchronized chord playback and interactive chord visualization experience.
- [ChatGPT by OpenAI](https://chatgpt.com/) — AI-assisted development, implementation, debugging, UI design and documentation.

ChordStudio is an independent project and is not affiliated with or endorsed by these services or their developers.

Special thanks to the developers and maintainers of the underlying tools and libraries:

- [Chordino / NNLS Chroma](https://isophonics.net/nnls-chroma), [Sonic Annotator](https://github.com/sonic-visualiser/sonic-annotator), [QM Vamp Plugins](https://vamp-plugins.org/).
- [LV-Chordia](https://github.com/openmirlab/lv-chordia), [ChordFormer](https://github.com/mwaseemrandhawa/ChordFormer) — upstream model research; see MODEL_SETUP.md.
- [BTC-ISMIR19](https://github.com/jayg996/BTC-ISMIR19) — optional pretrained chord-recognition model; use subject to the authors' terms.
- [Python Build Standalone](https://github.com/astral-sh/python-build-standalone), NumPy, SciPy, imageio-ffmpeg and FFmpeg.
- [MusicBrainz](https://musicbrainz.org/) and [Cover Art Archive](https://coverartarchive.org/).

Third-party components remain subject to their own licenses. This source package does not assign a license on behalf of the project owner. See [third-party notes](docs/THIRD_PARTY.md).

---

[English](README.en.md) · [Tiếng Việt](README.vi.md) · [Home](README.md)


[Publish GitHub Pages / Hướng dẫn đăng Google và Bing](PUBLISH.md). Website source is included in `docs/`.

## Native GPUI preview — Windows x64 (not yet validated)

[![Build Native GPUI](https://img.shields.io/badge/Build%20Native%20GPUI-Windows%20x64-465568?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/dat514/ChordStudio/actions/workflows/native-preview.yml)

The new Rust/GPUI desktop preview targets Windows x64 only. Push this source to your default branch, then choose **Actions → Build Native GPUI Preview (Windows x64) → Run workflow**. The workflow is already configured for Windows; no matrix edits or local developer tools are required. Download the artifact when the job succeeds and extract all files. It includes a private Python runtime if packaging passes; end users do not install Python manually. The native package is not a single standalone EXE yet.

Native compilation, desktop testing and real native screenshots are pending. The screenshots and Download EXE button above refer to the stable Classic v2.3.2 workspace. Some advanced features remain in Classic. See [NATIVE.md](NATIVE.md) for scope, build instructions and outstanding tests.
