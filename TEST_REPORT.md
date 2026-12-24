# ChordStudio v2.4.0 release verification

Release basis: exact v2.3.13 TEST approved by the user. Native launcher retained; final payload updates release notes, version display/cache keys and third-party notices. Application analysis, playback and model implementation remain unchanged from the approved TEST.

## Checks performed in the packaging environment (Linux + Chromium)

The release was promoted to v2.4.0 without changing analysis or playback logic. For this version, the 8 Python regression tests, workspace and Piano Roll browser checks, bilingual static website checks, syntax checks and embedded payload integrity checks were rerun successfully. Screenshots were regenerated with the new version.

| Check | Result |
|---|---|
| Application source vs approved TEST embedded ZIP | All 42 runtime files matched before release edits |
| PE32+ Windows x64 executable structure | Passed; native code/relocation sections retained |
| Final embedded ZIP CRC and runtime file content | Passed; matches the released application source manifest |
| Python syntax and JS `node --check` | Passed |
| Release storage/model regression tests | 8/8 passed |
| Workspace browser regression | Passed: beat grid, section labels, state-aware buttons, actual progress, playlist warning, library model search and per-song actions |
| Audio/video playback | Passed with synthetic WAV/WebM fixtures in Chromium |
| Sound Analyzer browser regression | Passed: waveform/playhead drag, note click, seek during playback, zoom/scroll and QM storage display |
| Static website browser regression | Passed: English/VI pages, five preview tabs, theme switch, asset references, download targets, 390 px layout |

Browser API responses were mocked; audio/video used synthetic fixtures. Static site was checked by inlining local resources because loopback navigation was blocked by the container browser. Deployment and the live download link have not been tested. No real AI inference accuracy benchmark is claimed. The release is not Authenticode-signed here, and Windows EXE execution, model downloads, native inference and GPU behavior remain unverified independently in this environment. User reported the preceding TEST was acceptable.

## Repeat checks

From the application source directory, install `requirements.txt` plus development dependencies (`playwright`, `beautifulsoup4`); install a Playwright Chromium build or set `CHROMIUM_PATH` to a local Chromium executable. Run:

```text
python tests/test_release_240.py
python tests/browser_workspace.py
python tests/browser_piano_roll.py
python tests/browser_website.py
python scripts/build_payload.py
```

Browser scripts generate demo screenshots. `tests/fixtures` contains synthetic test media, not user songs. The tests mock network/model responses; run independent Windows and real-engine smoke tests before publishing a general release. The supplied EXE is the small network-bootstrap package, not the offline runtime bundle.
