# Model setup — ChordStudio v2.4.0

## Chord recognition

| Model | Installation | Device | Source |
|---|---|---|---|
| BTC (default) | Download source and pretrained large-vocabulary checkpoint, install private Python environment, verify | CPU / Auto | [BTC-ISMIR19](https://github.com/jayg996/BTC-ISMIR19) |
| ChordNet | Install the ChordMini snapshot and checkpoint, install CPU PyTorch by default, verify | CPU / Auto; GPU only if verified | [ChordMini](https://github.com/ptnghia-j/ChordMini) |

BTC is not automatically replaced by ChordNet when it fails. Select an installed model that has passed verification. Setup prompts require approval before downloading and executing upstream code. BTC's legacy checkpoint conversion also requires a separate trust confirmation. Model weights are downloaded separately and are not included in the EXE or source overlay. Python 3.11/3.12 x64 is used for the separate model environments; the app may reuse an existing compatible interpreter.

## Rhythm

QM Vamp uses Sonic Annotator and the QM plugin for tracked beats. Install/verify it independently; choose QM in the rhythm setting. Local BPM is built into the app and can create a regular grid without external weights. The two rhythm tools are not chord models.

## States and progress

Missing: Install. Partial: repair/resume or delete local data. Installed/unverified: Verify (or repair). Ready: green dot; verified inference, not a claim of exact accuracy. A GPU selection is enabled only for a verified compatible device; CPU-only installation does not enable NVIDIA/AMD acceleration. During a download the progress percentage requires a known total byte count; otherwise downloaded bytes are shown without a fabricated percentage. Cache, unpack, setup and verification are separate phases.

## Storage and cleanup

Use Settings to choose or reuse an engine directory. Active folders: `btc`, `chordnet`, `qm-vamp`, `sonic-annotator`, `vamp-pack`. The total sums BTC, ChordNet and QM Vamp logical file sizes; retired `ultra` data is separate. Locally cached archives and virtual environments inside these folders count toward disk usage. External plugins and shared system caches do not. Local BPM needs no separate model data.

ChordFormer is retired. If you need disk space, use the old-model cleanup option (confirmation and managed-path checks) or close the application and manually remove only the old `ultra` directory after verifying its path. Never delete the full engines folder unless you intentionally want to remove all engines. Previous `mid`, Chordino or other historical data may also remain on disk; the app does not silently remove it. Existing analyzed songs can retain historical model names.

## Troubleshooting

- Not ready: inspect setup logs, confirm paths, then use the model's install/repair/verify action. A completed download alone is not Ready.
- BTC requires its own verified Python and real checkpoint, not a Git LFS pointer.
- ChordNet GPU unavailable: use CPU/Auto. The installer is CPU-first; a separate compatible environment is required for verified CUDA/ROCm. No automatic GPU setup or DirectML support.
- Sonic Annotator: this release accepts CSV rows with or without filename columns and no longer relies on the incompatible `--csv-omit-filenames` switch.
- YouTube 403/no formats: update the optional helper or import authorized local audio. No promise of bypassing restrictions.

See [upstream notices](docs/THIRD_PARTY.md) before installing or redistributing models/runtime packages.
