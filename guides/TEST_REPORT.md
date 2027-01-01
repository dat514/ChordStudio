# Validation v2.6.10 — Explorer File Browser

## Results

- **85 Python tests passed**, including 11 additional cases for format filters, folder-only preview, Unicode and ordering, duplicate entries, virtual/network paths, Shell response parsing, fallback and timeout behavior. The Windows Shell calls are mocked in the relevant unit tests.
- Chromium integration passed using real local HTTP endpoints and FFmpeg export, with mocked Quick Access items and Explorer dispatch. Covered opening/refreshing Quick Access, MP3 previews, type filter changes, back/forward/up/refresh, creating a directory, verified MP3 export and duplicate confirmation, and actual Sound Analyzer selection. Tested four viewport sizes: 1440, 1024, 768 and 390 px.
- Legacy grid: 240 cases plus regular 4/4 regression. Continuous grid: 2,440 cases, 499,951 source cells; no internal row gaps, no stretched cells, exact section boundaries.
- Website: both language pages, 11 preview tabs, theme switching, matching download URL and 390 px mobile layout.
- Windows x64 EXE cross-compiled successfully (PE32+ GUI). The source contains all files from the delivered v2.6.9 ZIP plus the two regression tests. No generated binaries, models, runtime, user data, or caches are bundled in the source.

## Limits

Quick Access uses the current user's Windows Shell namespace and includes local filesystem folders exposed by Explorer, which may include frequent folders as well as pinned folders. Virtual and network locations are not included; missing or inaccessible folders may fail to open. If the Shell query fails, ordinary places and drives remain available. The exact pin list, Windows/WebView2 focus, and Explorer reveal behavior require actual Windows testing. Screenshots use sample Quick Access paths, not the user's actual pinned folders. No remote GitHub push or release was made. No separate fix was attempted for the transient main UI issue that the user reported disappeared after restarting.

## Reproduce

```sh
python -m unittest discover -s tests -p 'test_*.py'
node tests/test_grid_267.cjs
node tests/test_grid_268.cjs
python tests/browser_file_browser_2610.py
python tests/browser_website.py
```

Browser tests need Playwright, BeautifulSoup and Chromium. Set `CHROMIUM_PATH` when using system Chromium. See [publishing instructions](PUBLISH.md) for the Windows build.
