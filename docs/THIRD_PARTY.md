# Third-party components / Thành phần bên thứ ba

The network-bootstrap EXE contains the ChordStudio application code and Go launcher, not downloaded Python wheels, external engines or BTC weights. The optional offline build embeds an additional private Python distribution and the Local engine dependencies. Retain upstream notices and comply with their redistribution conditions before publishing an offline build. In particular, imageio-ffmpeg downloads a wheel that may include an FFmpeg binary subject to LGPL/GPL obligations; check the actual bundled build and provide any required corresponding source/offer. No third-party model license is assumed by this project.

| Component | Source / license information |
|---|---|
| Go | https://go.dev/LICENSE |
| CPython | https://docs.python.org/3/license.html |
| Python Build Standalone | https://github.com/astral-sh/python-build-standalone |
| NumPy | https://github.com/numpy/numpy/blob/main/LICENSE.txt |
| SciPy | https://github.com/scipy/scipy/blob/main/LICENSE.txt |
| imageio-ffmpeg | https://github.com/imageio/imageio-ffmpeg |
| FFmpeg | https://ffmpeg.org/legal.html |
| Sonic Annotator | https://github.com/sonic-visualiser/sonic-annotator |
| Chordino | https://isophonics.net/nnls-chroma |
| QM Vamp | https://vamp-plugins.org/ |
| BTC | https://github.com/jayg996/BTC-ISMIR19 |

Runtime and model downloads are initiated only after user approval. The BTC legacy checkpoint conversion requires source verification and a separate trust confirmation.

The optional YouTube helper uses [yt-dlp](https://github.com/yt-dlp/yt-dlp). It is installed by the user only when requested. Use only for content you have permission to download, subject to applicable terms and laws. The website's illustrative waveform is decorative, and its application screenshots contain synthetic test data.

Optional MID uses [LV-Chordia](https://github.com/openmirlab/lv-chordia) (historical PyPI snapshot); ULTRA is an experimental adapter to [ChordFormer](https://github.com/mwaseemrandhawa/ChordFormer). See the root MODEL_SETUP.md for upstream requirements and limitations. Neither AI model is bundled. No real model inference or GPU performance claim is made by this release.


The experimental native preview additionally uses [GPUI](https://github.com/zed-industries/gpui) (Apache-2.0), [Rodio](https://github.com/RustAudio/rodio) (MIT or Apache-2.0), [Symphonia](https://github.com/pdeljanov/Symphonia) (MPL-2.0) and [rfd](https://github.com/PolyMeilex/rfd) (MIT), with transitive dependencies. Review the generated Cargo.lock and dependency licenses before publishing binaries. See NATIVE.md.
