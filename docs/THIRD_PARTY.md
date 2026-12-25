# Third-party components / Thanh phan ben thu ba

The small Windows EXE embeds the application and Go launcher, not Python runtime wheels, third-party model weights or optional engine packages. The optional bundled-runtime build has additional obligations; review actual binary licenses, notices and any corresponding-source requirements before distributing it. Keep the Go license in this directory. Upstream model licenses/weight redistribution rights are not inferred from public availability.

| Component | Upstream information |
|---|---|
| Go | https://go.dev/LICENSE |
| CPython | https://docs.python.org/3/license.html |
| Python Build Standalone | https://github.com/astral-sh/python-build-standalone |
| NumPy | https://github.com/numpy/numpy |
| SciPy | https://github.com/scipy/scipy |
| imageio-ffmpeg / FFmpeg | https://github.com/imageio/imageio-ffmpeg / https://ffmpeg.org/legal.html |
| librosa | https://github.com/librosa/librosa |
| PyTorch | https://github.com/pytorch/pytorch |
| Sonic Annotator | https://github.com/sonic-visualiser/sonic-annotator |
| QM Vamp / Vamp | https://vamp-plugins.org/ |
| BTC | https://github.com/jayg996/BTC-ISMIR19 |
| ChordNet / ChordMini | https://github.com/ptnghia-j/ChordMini |
| LV-Chordia | https://pypi.org/project/lv-chordia/ |
| Basic Pitch | https://github.com/spotify/basic-pitch |
| TorchCREPE | https://github.com/maxrmorrison/torchcrepe |
| ONNX Runtime | https://github.com/microsoft/onnxruntime |
| Beat This! | https://github.com/CPJKU/beat_this |
| CASM | https://github.com/zhanh-he/casm-beat-tracking |
| yt-dlp / EJS | https://github.com/yt-dlp/yt-dlp / https://github.com/yt-dlp/ejs |
| Deno | https://github.com/denoland/deno |

Engine downloads are opt-in. Only run source/checkpoints you trust and are permitted to use. BTC's legacy checkpoint conversion requires separate confirmation. GPU support depends on a compatible PyTorch environment and successful inference verification; no DirectML or automatic GPU runtime installer is included. Use YouTube import only for media you are authorized to save. The screenshots show the HTML application with synthetic demo data, not model benchmark results. ChordFormer is retired from active analysis; LV-Chordia is an optional active engine; old library entries can retain historical engine names. Chordify and ChordFlask are independent inspirations, not affiliated services.
