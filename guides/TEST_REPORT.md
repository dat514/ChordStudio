# Validation v2.6.6



63 Python tests passed. Chromium verified 87 source cells at 1440, 1024 and 390 px, including active-cell mapping and gaps within rows. The workspace suite passed at six viewport sizes. Tests used fixtures rather than the recording shown in the screenshot.

EXE x64 build chéo từ Linux, chưa ký số và chưa chạy trên Windows. Chưa đăng lên GitHub hoặc GitHub Pages.

## Reproduce

Run `python tests/browser_irregular_diagnostic.py` to check layout and cursor position across irregular bars.






Run `python tests/browser_controls_263.py` to verify both themes, dialog cancellation and protected prompts.


Run `python tests/browser_history_262.py` with Chromium to test local history across reloads and rapid toggling.


Run `python -m unittest discover -s tests` from the repository root with the project requirements installed. For `python tests/browser_workspace.py`, install Playwright, Beautiful Soup and Chromium. Set CHROMIUM_PATH to a suitable browser executable if needed. The browser test writes demo screenshots to docs/images and video.png at the root. It checks the rounded cursor, hover color, reduced motion, YouTube busy state and external link, navigation, modal sizes, playback, library and storage controls.
