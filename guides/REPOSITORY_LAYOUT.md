# Repository layout v2.6.6

`app/` is the runtime source; `app/web/` is the workspace. `launcher/` contains the current Go Windows launcher, `docs/` is bilingual GitHub Pages, `guides/` contains documentation, `scripts/` builds the embedded payload and `tests/` contains automated checks. `.github/workflows/build-v260.yml` builds Windows x64. Root requirements and version mirror app files. Runtime, models, song data and generated EXE files are intentionally excluded. Apply to a branch of the old checkout and review changes before committing. Preserve the repository license and unrelated files.
