# Validation v2.6.9 — Export & File Dialogs

## Results

- 74 Python tests passed, including 11 new export, picker and HTTP tests. Cases: MP3, WAV mislabeled as MP3, GIF-only rejection, invalid cache fallback, missing cache, Unicode and reserved names, existing files, concurrent exports, cleanup on failure, folder creation/navigation, local-only API checks, and actual exported media response.
- Chromium integration test passed with actual local HTTP server, FFmpeg export and DSP sample analysis. It exercises nested modal, filter, parent navigation, creation, Escape, duplicate cancellation/confirmation, exact receipt path, reveal/open dispatch arguments and four viewports (1440, 1024, 768, 390 px). The Explorer OS call was mocked. Demo paths in the screenshots were anonymized; the screenshots are not evidence of a Windows run.
- v2.6.8 grid source remains unchanged. Historical test coverage is preserved.

## Real audio export checks

Five previously provided audio files were independently exported using the new exporter and verified with FFprobe as MP3. The original files are not redistributed.

| Source | Export duration | Output bytes |
| --- | ---: | ---: |
| Doi Den Thang 13 drop.mp3 | 30.65 s | 1,226,924 |
| Fm_138BPM_Mel_Dem_Preview.wav | 20.9 s | 502,221 |
| Nhin_Ve_Phia_Anh_x_Them_Mot_Lan_Đau_2025_MH_.mp3 | 407.28 s | 16,292,092 |
| Tranh Duyen 2  - MH.mp3 | 407.14 s | 16,286,444 |
| XichLinh_138BPM_Preview.mp3 | 33.04 s | 1,058,315 |

## Packaging and regressions

- 240 legacy grid cases and 2,440 continuous-layout cases (499,951 cells) passed.
- EN/VI website, 11 preview tabs, theme and mobile layout passed.
- Windows x64 EXE cross-compiled successfully.

## Limits

The user's exact missing-file scenario was not reproduced on their Windows system. The original report does not establish that a GIF was written; testing mislabeled media is a defensive measure. The Windows Known Folder API, file attribute clearing, Explorer and WebView2 require target-machine testing. Native fallback and first-run/storage relocation dialogs remain OS-level. The duplicate prompt covers additional saves in the same open export dialog; existing names are always protected from overwrite. No models, audio uploads, runtime or user data are included in the source archive.

## Reproduce

```sh
python -m unittest discover -s tests -p 'test_*.py'
node tests/test_grid_267.cjs
node tests/test_grid_268.cjs
python tests/browser_export_picker_269.py
python tests/browser_website.py
```

Browser tests require Playwright, BeautifulSoup and Chromium. Set CHROMIUM_PATH for a system Chromium installation. Windows packaging uses Go cross-compilation, not a Windows execution test.
