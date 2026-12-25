# ChordStudio — English guide

[Home](../README.md) · [Website](https://dat514.github.io/ChordStudio/) · [Changes](../CHANGELOG.md)

![Workspace](../docs/images/analysis-dark.png)

## Workflow

Choose a desktop window or browser. Install and verify a chord engine (BTC, ChordNet or LV-Chordia) and rhythm engine (Beat This! with optional CASM, QM Vamp or built-in Local BPM). Import local media or authorized YouTube media. Review the beat-aligned chord score, live piano and exports. Reanalyze old local tracks if their timeline still drifts.

For Sound Analyzer, install optional Basic Pitch and CREPE full in Settings. Choose AI-first, Auto, Mono or Poly. The pitch viewer is read-only, with measured contours, zoom, pan and transport. Space starts/stops at the chosen anchor. A root pitch is not necessarily a major/minor key. Samples up to 600 seconds / 300 MiB are accepted; DSP remains available without AI weights.

[Model setup](MODEL_SETUP.md) · [Layout migration](REPOSITORY_LAYOUT.md) · [Publishing](PUBLISH.md) · [Test report](TEST_REPORT.md)

Screenshots are fixture-based UI demonstrations. Windows and optional neural inference still require target-machine verification before publishing.

## v2.5.2 — First launch and storage

The launcher is designed to prepare a private Python runtime with consent; no manual system-wide Python setup is intended. Internet is required for initial setup and optional models. Basic Pitch can request its own legacy Python 3.10 runtime. The startup selector supports English and Vietnamese. Settings → Storage provides a segmented managed-storage summary, per-engine sizes, estimates before installation, free disk space and Refresh. Confirm deletion of managed engines or saved song/video cache; external folders remain protected. Sound Analyzer now reports duration, note count, distinct pitches, peak/RMS and analysis sample rate, including samples with no stable pitch. Fresh Windows installation and neural inference still need verification before publication.
