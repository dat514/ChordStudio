# ChordStudio Native (Rust / GPUI) — preview 0.1

**Status / Trạng thái:** source migration preview, not a finished replacement for ChordStudio v2.3.2. The existing Windows launcher, Classic web UI, Pages website, Python DSP and optional AI adapters are preserved. No native executable was produced or tested in the preparation environment: Rust/Cargo and network access were unavailable. The workflow must successfully build on real runners before this is published as a binary.

## What is native in this preview?

- A GPUI workspace (`native/`): song library, audio/video file selection (audio analysis only), three analysis quality choices, device choice, a read-only chord grid, natural beat grouping without changing audio timestamps, and MIDI export.
- Read-only Sound Analyzer: YIN/FFT mono, approximate poly mode, pitch-event lanes and measured pitch contour, FL Studio/standard octave labels, note hover details, play/pause and seek. A Rust/Rodio player uses local audio files; the cursor reads its playback position, not a simulated clock.
- Symmetric peak waveform and played/unplayed colors; EN/VI and light/dark native controls.
- Python backend invoked as a local subprocess (`native_bridge.py`) with JSON results and real progress. No HTTP server in native mode; no model download at startup. Heavy DSP/model inference stays outside the UI thread.
- The **Classic / Settings** button closes the native window and opens the original UI in the system browser. YouTube search/import/MP4 playback, advanced chord editing, full chord catalog, Pitch Calculator/Circle of Fifths, engine management, storage cleanup and advanced settings remain in Classic and are NOT yet ported to native.

The native UI has not been compiled or visually verified. Native audio playback, file dialogs, GPUI timing, graphics and device-specific behavior still require manual checks. No claim is made that native uses less RAM or is faster than Classic until measured. Low uses Chordino when installed; otherwise it reports the built-in CPU fallback. Mid and Ultra cannot silently substitute another engine if unverified.

## GitHub Actions — Windows x64 only

1. Push all source files, including `.github/workflows/native-preview.yml`, to the default branch (`main` is assumed).
2. Open [Build Native GPUI Preview (Windows x64)](https://github.com/dat514/ChordStudio/actions/workflows/native-preview.yml).
3. Select **Run workflow**, choose the branch containing this source and select **Run workflow** again. The workflow also runs on relevant pushes to `native-gpui`.
4. After the Windows job succeeds, download **ChordStudio-Native-Preview-Windows-x64** under Artifacts. Extract the outer artifact and then `ChordStudio-Native-preview-Windows-x64.zip`. Keep the extracted folder intact and open `ChordStudio-Native.exe`.

The single configured runner is `windows-2022`. It sets up Python 3.12, Rust and the installed Visual Studio x64 developer environment, tests the backend and compiles GPUI. The packaging script creates and smoke-tests a relocated private Python runtime with Astral uv. If all steps pass, end users do not need to install Python, Rust or Visual Studio. No optional AI model weights are bundled. The workflow uploads artifacts only; it does not publish a Release. The Windows preview is not a standalone one-file EXE yet. Native UI compilation and visual verification are still pending. If a build fails, open the red step and copy the actual error log. The generated Cargo.lock is included as an artifact; commit it after a successful build for reproducibility.

Linux and macOS builds are intentionally disabled in the workflow and are not supported release targets. Some platform-neutral source and packaging code is retained for possible future development.

## Local development (optional, Windows only)

GitHub Actions does not require any of these local tools. If you prefer to develop on your machine, install stable Rust with the MSVC target, Visual Studio C++ Build Tools and Windows SDK, and Python 3.12. Open Developer PowerShell for Visual Studio at the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt uv
$env:CHORDSTUDIO_PYTHON = (Resolve-Path .\.venv\Scripts\python.exe).Path
$env:CHORDSTUDIO_HOME = "$env:LOCALAPPDATA\ChordStudioNativeTest"
cargo run --manifest-path native/Cargo.toml
```

`CHORDSTUDIO_BACKEND` optionally points to the directory containing `native_bridge.py`. `--self-test` checks the runtime without opening a window. `--web` opens Classic without a GPUI window. Both modes use the same backend and library. Quit Classic with Settings → Quit before switching back to native. Do not run both modes or the stable Windows app simultaneously against one library.

### User data / Dữ liệu

Windows uses `%LOCALAPPDATA%\ChordStudio`, or the previously selected directory from `%LOCALAPPDATA%\ChordStudioLauncher\storage.json` when valid and available. `CHORDSTUDIO_HOME` overrides this for development. Engine-folder reuse and pasted paths remain in Classic Settings. Keep optional engines in a writable, fixed location; a Python venv can break when its base interpreter is moved. GPU acceleration requires compatible hardware and PyTorch; CPU availability is model-specific. Never use untrusted model weights.

## Before public release

- Run the Windows workflow successfully; test import, playback, seeks, audio/beat sync, sample analysis, MIDI, language/theme, Classic handoff and local data preservation on actual desktops.
- Finish native screens for the features still in Classic. Model GPU inference, Windows 10/11 and security/signing tests remain outstanding.
- Verify optional model licenses and all packaged runtime/Rust dependencies' redistribution terms; FFmpeg may impose GPL/LGPL corresponding-source obligations. Retain license notices. This preview is an engineering build, not a publication-ready distribution.
- Keep the existing stable v2.3.2 Release and `ChordStudio.exe` download link until native builds pass. Publish any trial build as a GitHub pre-release, with OS/architecture in asset names. Website and GitHub Pages remain in `docs/`; no separate website zip is needed.
