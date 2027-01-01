# ChordStudio — English guide

[Home](../README.md) · [Website](https://dat514.github.io/ChordStudio/) · [Changes](../CHANGELOG.md)

![Workspace](../docs/images/analysis-dark.png)

## Workflow

Choose a desktop window or browser. Install and verify a chord engine (BTC, ChordNet or LV-Chordia) and rhythm engine (Beat This! with optional CASM, QM Vamp or built-in Local BPM). Import local media or authorized YouTube media. Review the beat-aligned chord score, live piano and exports. Reanalyze old local tracks if their timeline still drifts.

For Sound Analyzer, install optional Basic Pitch and CREPE full in Settings. Choose AI-first, Auto, Mono or Poly. The pitch viewer is read-only, with measured contours, zoom, pan and transport. Space starts/stops at the chosen anchor. A root pitch is not necessarily a major/minor key. Samples up to 600 seconds / 300 MiB are accepted; DSP remains available without AI weights.

[Model setup](MODEL_SETUP.md) · [Layout migration](REPOSITORY_LAYOUT.md) · [Publishing](PUBLISH.md) · [Test report](TEST_REPORT.md)

Screenshots are fixture-based UI demonstrations. Windows and optional neural inference still require target-machine verification before publishing.

## v2.5.2 — First launch and storage

The launcher is designed to prepare a private Python runtime with consent; no manual system-wide Python setup is intended. Internet is required for initial setup and optional models. Basic Pitch can request its own legacy Python 3.10 runtime. The startup selector supports English and Vietnamese. Settings → Storage provides a segmented managed-storage summary, per-engine sizes, estimates before installation, free disk space and Refresh. Confirm deletion of managed engines or saved song/video cache; external folders remain protected. Sound Analyzer now reports duration, note count, distinct pitches, peak/RMS and analysis sample rate, including samples with no stable pitch. Fresh Windows installation and neural inference still need verification before publication.

## v2.6.0 — Soft UI

Light and dark themes were restyled: rounded panels, raised buttons, logo colours and consistent line icons. Workflow and stored data are unchanged.

## v2.6.1 — Soft Motion

Choose a launch card on Windows. Standalone is preselected. Switch language before opening. The previous dialog is available automatically if WPF fails.

Press Ctrl+K and type to filter analyzed songs. Start a YouTube search to see the loading indicator and results. **Watch** opens a new tab. **Analyze** opens import options. Changing the query discards stale responses.

A rounded highlight follows the playback clock. Hovering lights up individual cells. Dropdown motion requires browser support for base-select. Windows reduced motion preferences are respected.

## v2.6.2 — Library & Motion

Toggle Library to slide the sidebar in or out. Chord cells and controls below the navigation bar have inset shading. Piano keys react as individual notes change. Settings → Storage → Refresh shows an animated scan followed by the measured breakdown.

Find songs → Search YouTube keeps up to 12 submitted queries, including pasted links, in this browser profile’s local storage. Click to search again, × to remove one, or Clear all. A 90-minute result reads 1h30m. Videos over 30 minutes, live streams and upcoming videos show the reason next to Analyze and on hover.

Displaying analyzed songs requests YouTube thumbnails from i.ytimg.com by video ID and caches them in each song folder. FFmpeg reads supported embedded artwork from local MP3/WAV files without an online lookup. Missing covers fall back to the note icon. Dialog exit motion requires support for discrete display and overlay transitions.

## v2.6.3 — Soft Controls

Click outside Settings or Find songs to dismiss them. Dragging a slider out of a dialog keeps it open. Clicking outside a confirmation cancels the action. Required installer questions still need an explicit answer.

Buttons and selectors share the Capo inset style. Dropdown list styling depends on browser support for CSS base-select. Seek handles are round, scrollbars are consistent and music tools have rounded panels. The website now includes a Tools preview.

## v2.6.4 — Soft Contrast

Analysis guidance and engine status panels now have rounded corners. Vertical scrollbars and chord cell outlines adapt to the light and dark themes.

## v2.6.9 — Export & File Dialogs

- **Verified MP3 export** — Select a destination, export a real decodable MP3, and see its exact full path and size. Existing valid MP3 streams are remuxed without lossy re-encoding; invalid caches fall back to original playable audio. Files are never overwritten.
- **Save receipt** — Open the saved MP3 in Explorer (select the file), open its folder, or copy its path. Keep the dialog open after saving; creating an additional copy within the same dialog requires confirmation. Default to the Windows Music known folder when no export location was saved.
- **In-app file browser** — The Duyệt/Browse controls for MP3 export and model location, local song import and Sound Analyzer share a modal inside ChordStudio. Navigate local drives and common folders, filter, enter a path and create a folder. Escape cancels the topmost dialog. The optional native file picker and startup/storage-location chooser remain OS dialogs.
- **Grid** — The continuous grid from v2.6.8 and all analysis engines remain unchanged.

![MP3 receipt](../docs/images/export-mp3-dark.png)

![In-app browser](../docs/images/file-picker-dark.png)

## v2.6.8 — Continuous Grid

- **Continuous grid** — Every real beat occupies exactly one equal-sized cell. Rows fill from left to right, including irregular bars, pickups and estimated section cuts. Only the final row may be incomplete.
- **Section labels** — The left ribbon still shows the section active at the first beat of a row. A section that starts mid-row has a small colored label on its exact starting beat. Downbeat lines remain at the detected beat; no artificial beats, stretched cells or extra blank rows.
- **Playback** — Saved analyses, chord edits, timestamps, MIDI, original library keys and playback indices are unchanged. No re-analysis is required for this display fix.

![Continuous grid / Bảng hợp âm liên tục](../docs/images/grid-continuous-dark.png)

## v2.6.7 — Grid Stability (historical / bản trước)

- **Grid** — Every real beat occupies exactly one column, including irregular measures and section cuts. Long measures wrap without widening the entire grid. Unused space can remain at row ends.
- **Playback** — Original timestamps, beat indices, section labels, edits and MIDI are unchanged. Held chords and N.C. keep their existing meaning. The original key remains visible in the library.

![Uniform beat cells / Ô phách đồng đều](../docs/images/grid-irregular-dark.png)

## v2.6.6 — Chord Grid & Keys (historical / bản trước)


- Irregular measures now distribute their columns across real beat cells. No artificial beats or timing changes. Blank bordered cells still indicate held chords.
- The sidebar and analyzed-song results show searchable original keys. Missing metadata falls back to the saved analysis without modifying the recording or running inference again.


## Screenshots · v2.6.9

### Library and original keys

![Library and original keys](../docs/images/library-dark.png)

### Beat settings

![Beat settings](../docs/images/calibration-dark.png)

### Sound Analyzer

![Sound Analyzer](../docs/images/sound-dark.png)

### Tools

![Tools](../docs/images/tools-dark.png)

### Storage

![Storage](../docs/images/storage-dark.png)


## v2.6.10 — Explorer File Browser

The in-app browser loads local filesystem folders from Windows Quick Access (pinned and frequent), in Explorer order. Use the reload button if you change pins. Common locations and drives remain available if Explorer cannot be queried. When browsing for an MP3 destination, existing MP3s are visible by default, with type and size; they are preview-only. Change the file type dropdown to filter media imports, or show all files in folder mode. Back, Forward, Up and Refresh navigate without leaving the app.
