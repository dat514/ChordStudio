# Publish v2.6.10 — Explorer File Browser

## Before release

This full source package is based on the delivered v2.6.9 full source package (derived from the verified upstream v2.6.6 tracked tree); it omits .git history, generated binaries, model weights and user data. Keep your Git history, licenses and unrelated source. Back up first. Do not remove song data, engines or runtimes. Run `python scripts/migrate_layout.py` (dry run) if you want to retire old root-level app files, then use `--apply` only after reviewing. The new launcher build supersedes the old repack workflows; use `Build ChordStudio Windows x64 v2.6.10` in Actions rather than legacy launcher jobs.

For this v2.6.9 -> v2.6.10 update, extract the source ZIP into a temporary folder and copy its contents into the existing repository checkout, including `.github` and `docs/.nojekyll`. Do not replace `.git`. Run `git status --short` and `git diff --stat`; all prior tracked paths are retained. Upload the EXE separately to Releases, not into the source tree. The root RELEASE_NOTES.md is a link to the actual release text in guides/RELEASE_NOTES.md.

## Build

Developer requirements: Python 3.12 x64 and Go 1.23+; these are not manual end-user requirements. Run `Build-EXE.bat` on Windows or:

```bat
python scripts/build_payload.py
python launcher/make_resource.py
cd launcher
go build -trimpath -ldflags="-s -w -H=windowsgui" -o ../ChordStudio_v2.6.10.exe .
```

The EXE carries the application payload only. On first launch it asks to download a private, SHA-256-checked Python runtime and installs dependencies. Basic Pitch can separately request its pinned legacy Python 3.10 runtime. This is an online-bootstrap build, not a fully offline installer. No models are bundled. On clean Windows, test first setup, both languages, all three window modes, Basic Pitch/CREPE verification and actual sample analysis before publishing.

## GitHub release

- Tag: `v2.6.10`
- Title: `ChordStudio v2.6.10 — Explorer File Browser`
- Asset: `ChordStudio_v2.6.10.exe`
- Paste `guides/RELEASE_NOTES.md` into the description. Use stable only after the clean-PC and real sample checks; otherwise make a draft/prerelease.
- Pages: Settings → Pages → Deploy from branch → `main` → `/docs`.
- Exact download URL: https://github.com/dat514/ChordStudio/releases/download/v2.6.10/ChordStudio_v2.6.10.exe (works after publication).

When updating an older checkout, back up its existing `launcher/` folder and replace that folder with the one in this ZIP rather than merging old Go files into it. Review legacy workflow jobs and disable/retire them if they build the old entry points. This prevents duplicate Go `main` functions. Root documentation links are provided for old README URLs.
