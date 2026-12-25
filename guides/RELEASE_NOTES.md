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
