# Build & publish v2.4.0

## Source overlay, not a new repository

The ZIP contains the complete Python application and HTML/CSS/JS workspace recovered from the approved TEST build, updated documentation/site and payload/repack tooling. It does not contain the original native Go launcher source, git history, CI configuration or every original repository file because cloning the upstream repository was unavailable in the packaging environment. Do **not** replace the entire repository with this ZIP. Apply it to the existing `dat514/ChordStudio` checkout; preserve `.git`, `launcher/`, `.github/`, existing licenses, older assets and any files not in the overlay. Merge the new regression tests rather than removing upstream tests.

Example (PowerShell from a folder containing the ZIP and an existing repo checkout):

```powershell
Expand-Archive .\ChordStudio_v2.4.0_ALL_IN_ONE.zip .\release-source -Force
Copy-Item .\release-source\* .\ChordStudio\ -Recurse -Force
cd .\ChordStudio
git status --short
git diff --stat
```

Check the diff, particularly `scripts/build_payload.py` and `scripts/payload-files.json`. The explicit manifest includes the new `beat_structure.py` and excludes marketing images, tests, caches, engines and user data from the EXE. Keep any site-verification HTML files and other existing assets in `docs/`.

## Build

Use Windows x64 with Python 3.12 and Go for developer builds. The original `Build-EXE.bat` (retained from the repository) invokes the updated payload builder and compiles the existing `launcher/main.go` and `launcher/portable.go`. The upstream GitHub Actions **Build Windows EXE** workflow also works with the updated payload builder; choose `offline: false` for the small network-bootstrap EXE, or `true` to bundle the runtime on Windows. The latter was not built or tested here; check bundled third-party notices and redistribution obligations.

```powershell
python scripts/build_payload.py
$env:GOOS = 'windows'
$env:GOARCH = 'amd64'
$env:CGO_ENABLED = '0'
New-Item -ItemType Directory -Force dist | Out-Null
go build -trimpath -ldflags '-s -w -H=windowsgui' -o dist/ChordStudio_v2.4.0.exe launcher/main.go launcher/portable.go
```

The supplied `ChordStudio_v2.4.0.exe` was produced by re-embedding the release payload in the exact user-approved `ChordStudio_2_3_13_TEST.exe`, preserving native executable code/relocations. To reproduce that packaging path (not a fresh Go compilation):

```powershell
python scripts/repack_approved.py C:\path\ChordStudio_2_3_13_TEST.exe dist\ChordStudio_v2.4.0.exe
```

The repacker checks the exact SHA-256 of the approved base. For a new native launcher, use the normal Go build path instead. Source archives can have different ZIP timestamps, so regenerated payload hashes may differ.

## Verify and release

1. Install the Python dependencies from `requirements.txt` for development tests. Run `python tests/test_release_240.py`; see `TEST_REPORT.md` for scope and browser tests. On Windows, launch the EXE, test library migration, install/verify BTC and ChordNet, verify QM Vamp, playback, MIDI and authorized media import. Do not publish an unsigned or unverified runtime as a tested offline build.
2. Commit the overlay to your intended branch and review before pushing. Do not commit engine downloads, virtual environments, app data or test media from users.
3. Open [New release](https://github.com/dat514/ChordStudio/releases/new). Tag `v2.4.0`, title `ChordStudio v2.4.0 — AI Engine & Workflow Update`. Use `RELEASE_NOTES.md` as the body and attach the separately supplied `ChordStudio_v2.4.0.exe`. The separate changelog may be used as the detailed release description; `RELEASE_NOTES.md` is the shorter alternative. The EXE checksum is recorded in `SHA256SUMS.txt` inside this source package. Verify existing tag/release status first; do not overwrite an existing release without review. Mark as latest, not a prerelease, when Windows testing is accepted.
4. The website and README use the version-specific `/releases/download/v2.4.0/ChordStudio_v2.4.0.exe` (update this URL when releasing a new version). Upload the asset with exactly that name so the download link keeps working.
5. GitHub Pages: [Settings → Pages](https://github.com/dat514/ChordStudio/settings/pages), deploy from the default branch and `/docs`. The overlay contains English `docs/index.html`, Vietnamese `docs/vi.html`, responsive CSS, theme/preview JS, assets, sitemap and robots directives. Existing search verification files may be preserved. Check both language pages, mobile layout, release links and screenshot paths after deployment.
6. Submit `https://dat514.github.io/ChordStudio/sitemap.xml` in Google Search Console and Bing Webmaster Tools if you manage those properties. No search ranking or indexing guarantee.

The ZIP and EXE are prepared for manual publishing; no remote commit, push, tag, Release or website deployment was performed here.
