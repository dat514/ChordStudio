# ChordStudio v2.4.0 — AI Engine & Workflow Update

A major refinement of v2.3.5, focused on reliable model management, beat-aligned chord display, and a smoother music-production workflow.

## What's new
- **BTC** is now the default chord model, with **ChordNet** as the alternative. Retired Low/Chordino, LV-Chordia and ChordFormer. QM Vamp and Local BPM remain rhythm tools.
- Redesigned chord grid with beat-aligned barlines and vertical, color-coded, estimated Intro/Verse/Chorus labels.
- Improved model installation/verification, actual per-file download progress, green Ready indicators, and storage usage for both models and QM Vamp.
- Song library now shows the analysis model and includes per-song MP3 export, deletion and video-cache actions.
- Click cover art/video to play or pause; drag the Sound Analyzer Piano Roll playhead or waveform to seek continuously.
- Improved YouTube format selection and audio fallback, playlist warnings, helper updates and clearer 403/no-format errors.
- Updated bilingual documentation and website.

## Download
Windows 10/11 x64: download **ChordStudio_v2.4.0.exe**. The small EXE prepares a private runtime on first use if necessary; optional model weights are downloaded separately. Keep your existing storage folder and verify the models you want to use.

## Notes
BTC is CPU-only in the current integration; ChordNet GPU requires a compatible verified runtime. Song sections and recognition results are estimates. YouTube downloads are optional and may fail due to external restrictions; only import authorized media. The release preserves the launcher from the user-approved TEST build; independent Windows and real-model inference verification remains outstanding.

Full changelog: https://github.com/dat514/ChordStudio/blob/main/CHANGELOG.md
Website: https://dat514.github.io/ChordStudio/
