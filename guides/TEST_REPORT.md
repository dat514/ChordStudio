# Validation v2.6.4



61 Python tests passed. Chromium checks covered six viewport sizes, both themes, computed panel radii and scrollbar colors. Screenshots were inspected with scrollbars visible. The Windows x64 executable was cross-built on Linux and is unsigned. It has not been run on Windows. YouTube checks use fixtures. GitHub and GitHub Pages have not been published.

## Reproduce



Run `python tests/browser_controls_263.py` to verify both themes, dialog cancellation and protected prompts.


Run `python tests/browser_history_262.py` with Chromium to test local history across reloads and rapid toggling.


Run `python -m unittest discover -s tests` from the repository root with the project requirements installed. For `python tests/browser_workspace.py`, install Playwright, Beautiful Soup and Chromium. Set CHROMIUM_PATH to a suitable browser executable if needed. The browser test writes demo screenshots to docs/images and video.png at the root. It checks the rounded cursor, hover color, reduced motion, YouTube busy state and external link, navigation, modal sizes, playback, library and storage controls.
