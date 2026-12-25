# Model setup / Cài đặt model

Install from Settings → Engine. Select a model, download and verify it. Ready means a successful verification, not merely downloaded files. Keep enough disk space for isolated Python environments. A missing or failed pitch model is never reported as active AI.

| Engine | Role | Upstream |
|---|---|---|
| BTC | Default CPU chords | [BTC](https://github.com/jayg996/BTC-ISMIR19) |
| ChordNet | Alternative chords | [ChordMini](https://github.com/ptnghia-j/ChordMini) |
| LV-Chordia | Alternative, five checkpoints | [PyPI](https://pypi.org/project/lv-chordia/1.1.0/) |
| Beat This! final0 | Beat/downbeat | [Beat This!](https://github.com/CPJKU/beat_this) |
| CASM | Experimental decoder | [CASM](https://github.com/zhanh-he/casm-beat-tracking) |
| Basic Pitch 0.4.0 | Polyphonic notes / ONNX | [Spotify](https://github.com/spotify/basic-pitch) |
| TorchCREPE 0.0.24 full | Monophonic pitch | [TorchCREPE](https://github.com/maxrmorrison/torchcrepe) |

Basic Pitch and CREPE are separate optional CPU environments. Basic Pitch uses Python 3.10 x64; CREPE uses supported Python 3.11/3.12 and CPU torch/torchaudio. Allow the installer to prepare dependencies. Verification checks package files, model weights and inference. Reverify after changing environments. The optional model weights are not redistributed in this ZIP or EXE. The full CREPE checkpoint is approximately 85 MB before dependencies; installed environment sizes vary. Sound Analyzer uses verified AI if selected, falls back to DSP on failure and reports its actual method. Do not treat candidate key scores as calibrated probabilities.

New model folders: `engines/chords/`, `engines/rhythm/`, `engines/pitch/`, `engines/tools/`. Compatible existing installs remain in place; do not manually move venvs. Remove only a selected engine through its protected maintenance menu. BTC CPU-only; GPU is offered only where the respective engine has verified inference. CASM is experimental. Local BPM, YIN and spectral dictionary are built in. No automatic artwork lookup.

See [test report](TEST_REPORT.md) for real-inference limitations of this distribution.

## v2.5.2: storage and setup compatibility

The EXE can bootstrap a private Python 3.12 base runtime. Basic Pitch may request a separate pinned Python 3.10 legacy runtime. The model installers select `pip --progress-bar raw` only if the current pip supports it, otherwise `on`. A previously incomplete environment can be repaired rather than removed. The Settings engine list and Storage overview display rough CPU download/installed size ranges, not guarantees; the measured installed size is refreshed on request. Use Refresh after manual changes. A ready state still requires actual inference verification. Python 3.10 is a legacy runtime, so use DSP if you prefer not to install it.
