# ChordStudio v2.4.0 — AI Engine & Workflow Update

[Tiếng Việt](README.vi.md) · [Website](https://dat514.github.io/ChordStudio/) · [Download EXE](https://github.com/dat514/ChordStudio/releases/download/v2.4.0/ChordStudio_v2.4.0.exe)

ChordStudio by dat514 is a free, local-first Windows music analysis workspace for chord progressions, BPM, keys, sample pitch and MIDI export.

![ChordStudio workspace, demo data](docs/images/analysis-light.png)

## Features

- **BTC** is the default CPU chord model. **ChordNet** is an alternative model, with GPU available only when a compatible environment passes actual verification. QM Vamp is a separate optional rhythm tool; built-in Local BPM creates a regular beat grid. Chordino/Low, LV-Chordia and ChordFormer are no longer active chord options.
- Beat-aligned grid with barlines, blank continuation cells, mid-bar changes, rests and synchronized cursor. Estimated Intro, Verse and Chorus sections appear on slim colored left-margin labels. Section estimation is heuristic rather than benchmarked structure recognition.
- Song library with search, actual analysis model, per-song actions, MP3 export and deletion; click artwork or video to toggle playback.
- Searchable chord catalog, chord-note inspection, pitch calculator, Circle of Fifths and chord/bass MIDI export.
- Read-only Sound Analyzer with note names, Hz, cents, octave display and approximate monophonic/polyphonic results. Drag the playhead or waveform to scrub continuously. Chord preview audio, metronome volume and count-in are playback aids.
- Model reuse, state-aware install/verify/delete actions, green Ready indicator, actual per-file download progress when size is known, and file-size accounting for BTC, ChordNet and QM Vamp.
- Optional YouTube search/import for authorized media, playlist warnings, single-video selection, format fallback and explicit errors. YouTube availability is not guaranteed.
- Vietnamese and English interface; light and dark palettes.

## Getting started

1. Close the previous app, download the Windows x64 `ChordStudio_v2.4.0.exe`, then run it. The small EXE prepares its private Python runtime over the network if absent; no manual Python installation is normally required for app startup.
2. Keep your existing storage folder. In Settings, install or verify BTC/ChordNet and choose one that is Ready. You may separately install QM Vamp or use Local BPM.
3. Import a supported local audio/video file, analyze, inspect the beat grid and correct results where needed before exporting MIDI. Reanalyze older library entries to obtain new section metadata.

Existing library data is kept; retired engine folders are not removed automatically. Disk usage reports logical file sizes within the managed engine folder, including QM Vamp/Sonic Annotator/install archives; externally installed plugins are not counted.

## Limitations

Model weights are not bundled. The initial model installs are opt-in; review upstream terms and trust before running external code/checkpoints. GPU support depends on a separately compatible PyTorch runtime and verified inference (no automatic GPU installer or DirectML; BTC integration is CPU-only). Song sections, chords, key and beats are estimates. Sound Analyzer is not a pitch editor. Live YouTube downloads can fail due to server-side restrictions. The release is derived from the user-approved v2.3.13 TEST; independent Windows launch and real-model inference tests were not available in the packaging environment. Screenshots are the actual HTML UI with synthetic data, not inference benchmarks.

See [model setup](MODEL_SETUP.md), [release history](CHANGELOG.md), [publishing](PUBLISH.md) and [upstream notices](docs/THIRD_PARTY.md).
