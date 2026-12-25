# ChordStudio v2.4.5 TEST

Baseline: v2.4.4 TEST. Source changes to playback, browser UI, startup chooser and icon assets; no inference model or saved analysis changes.

## Verified
- Browser regression before fix: 72 immediate/settled mismatches across 36 selected-cell clicks, at irregular fractional beat boundaries with three calibration offsets. Actual Chromium media timestamps truncated below the requested boundary.
- After fix: 0 mismatches in those same 72 checks (36 clicks); latest request wins across rapid cell clicks and range inputs. Real range pointer drag, A/B loop exit on manual seek outside the loop, seek before metadata, longer audio to short video source switch, real video seeks all pass.
- 26 Python unit tests pass (including mocked startup chooser and fallback).
- Chromium regression: long/short/medium song switch, real media playback, 10 seeks, immutable printed score, visual offset, library menu and visible barlines, live piano, four settings tabs and responsive settings all pass.
- EXE packaging: exact approved v2.4.0 base launcher hash, prior sections checked except documented launch mode patch/payload pointer, embedded zip verified against current files.

## Not verified
- Native Windows execution, WPF chooser/WebView2 runtime or model inference on a Windows machine.
- The user's real track and output-device latency; test audio/video and chord labels are local test fixtures.
- Website deployment. EXE Explorer icon remains the legacy resource; app/web favicon files and WPF chooser icon changed.

A click on a beat seeks up to 2 ms inside that beat to avoid floating point truncation. No source timing is modified. Explicit seek outside active A/B loop disables looping. During pending decoder seek the provisional clock is the latest request; normal playback resumes using currentTime.
