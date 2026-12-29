# Validation v2.6.8 — Continuous Grid

## Test results

| Test | Result |
| --- | --- |
| Node continuous score invariants | 2,440 cases; 499,951 beat cells |
| Previous grid regression | 240 cases plus regular 4/4 |
| Python unit tests | 63 passed |
| Chromium geometry and cursor | 80 layouts; 15,824 rendered cells; 2,512 cursor probes |
| Maximum cell width/height spread | 0.016 / 0.000 px (subpixel rounding) |
| Internal empty slots, fake beats, marker/chord overlap | 0 in tested layouts |
| Existing workspace browser suite | 6 viewport sizes; real WAV/WebM toggle; dialogs/library/navigation passed |
| Website | EN/VI, 9 preview tabs, theme, download target, mobile passed |
| Windows PE32+ x64 | Cross-compiled; embedded ZIP payload and version verified |

The browser test includes a 266-cell synthetic timeline at 65.22 BPM to stress the reported failure, regular 3/4 and 4/4, subdivided 6/8, very short/long irregular bars, pickups, rapidly changing sections, legacy missing flags, a single beat, and analyses without sections. It checks four screen sizes/density/theme configurations. In the synthetic 266-cell case, v2.6.7 left 38 empty slots across 7 non-final rows plus 5 blank spacer rows. v2.6.8 uses 17 rows with no holes before the final row and no blank spacer rows. Every real cell keeps its original index and data.

## Audio-derived tests

Five files from the user's prior uploads were decoded through the existing offline feature routines (`decode`, `rhythm`, `pitch_features`, `harmonies`, `estimate_sections`). The DSP test harness is separate from the production neural-analysis entry point; the following results are layout fixtures, not chord/BPM accuracy claims. The original time/chord values are also retained in an irregular-bar stress variant for each file.

| Input | Audio length | Estimated BPM in test | Beat cells |
| --- | ---: | ---: | ---: |
| Doi Den Thang 13 drop | 30.6 s | 91.88 | 48 |
| Fm_138BPM_Mel_Dem_Preview | 20.9 s | 183.54 | 65 |
| Nhin Ve Phia Anh x Them Mot Lan Dau | 407.3 s | 69.00 | 469 |
| Tranh Duyen 2 - MH | 407.1 s | 69.00 | 469 |
| XichLinh preview | 33.0 s | 69.45 | 40 |

Audio and generated private analysis data are not included in the source archive. The exact affected recording from the screenshot was not provided. No real BTC, ChordNet, LV-Chordia or Beat This! + CASM inference was run; optional engine weights are not installed here. The EXE was compiled on Linux for Windows x64, not launched on Windows or signed. Actual Windows WebView2 behavior and clean-machine setup remain to be tested.

## Reproduce

```sh
node tests/test_grid_267.cjs
node tests/test_grid_268.cjs
python -m unittest discover -s tests -p 'test_*.py'
python tests/make_grid_audio_fixtures_268.py /path/to/audio /path/to/private-fixtures
python tests/browser_grid_268.py --fixtures /path/to/private-fixtures
python tests/browser_workspace.py
python tests/browser_website.py
```

Browser tests require Playwright, BeautifulSoup and Chromium. Set CHROMIUM_PATH if using a system Chromium executable. The new browser test can run without private audio fixtures using its built-in ten synthetic timelines. The source ZIP contains every file from the previously delivered 2.6.7 full source package plus new tests and grid images. GitHub remote is not updated.
