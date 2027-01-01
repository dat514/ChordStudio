<div align="center">
  <img src="docs/favicon.png" width="88" alt="ChordStudio logo" />
  <h1>ChordStudio</h1>
  <p><strong>Listen. Analyze. Make music.</strong></p>
  <p>AI chord recognition · Beat tracking · Sample pitch analysis</p>
  <p><a href="https://github.com/dat514/ChordStudio/releases/download/v2.6.10/ChordStudio_v2.6.10.exe"><strong>Download v2.6.10 for Windows</strong></a> &nbsp; | &nbsp; <a href="https://dat514.github.io/ChordStudio/">Website</a> &nbsp; | &nbsp; <a href="https://github.com/dat514/ChordStudio/releases">Releases</a></p>
  <p>Windows 10/11 x64 · Local processing · Optional AI models</p>
</div>

[Tiếng Việt](guides/README.vi.md) · [English](guides/README.en.md) · [Model setup](guides/MODEL_SETUP.md) · [Changelog](CHANGELOG.md)

![ChordStudio workspace](docs/images/analysis-dark.png)

## What's new in v2.6.10 — Explorer File Browser / Có gì mới

- **Explorer Quick Access** — Reads local filesystem folders from the current user's Windows Explorer Quick Access (including pinned and frequent folders), in Explorer order. Refresh on opening or with the dedicated reload button; no pin/unpin changes and no cloud upload. If unavailable, common folders and drives remain usable.
- **Format-aware file list** — MP3 destination browsing shows existing MP3s by default, with their names, types and sizes. Choose other filters to preview files. The media picker supports all supported audio/video, audio-only, video-only and individual extensions. Folder mode never selects or overwrites an existing file.
- **Navigation** — Back, Forward, Up, Refresh, an editable path, search, and independently scrolling Quick Access / folder pane. Light and dark themes, in-app modal behavior and verified MP3 export are retained.
- **Quick Access từ Explorer** — Hiện thư mục cục bộ đã ghim và thư mục thường dùng mà Windows Explorer trả về; giữ thứ tự, tự làm mới khi mở hoặc nhấn ↻. Không sửa các mục ghim hay gửi đường dẫn lên mạng. Nếu Windows không trả dữ liệu, vẫn dùng được các thư mục chuẩn và ổ đĩa.
- **Lọc theo định dạng** — Khi duyệt nơi lưu MP3, hiện các MP3 đang có, loại file và dung lượng; hỗ trợ đổi bộ lọc. Khi mở nhạc, có thể lọc riêng WAV/FLAC/MP3/MP4 và các định dạng hỗ trợ. Chọn thư mục không chọn hoặc ghi đè file cũ.
- **Điều hướng** — Quay lại, Tiến tới, Thư mục cha, Làm mới, tìm kiếm và thanh đường dẫn. Giữ nguyên modal, xuất MP3 đã xác minh và bảng hợp âm liên tục.

![Explorer File Browser](docs/images/file-picker-dark.png)

<sub>UI test with example Quick Access folders; the actual Windows Shell enumeration requires target-PC validation. / Ảnh demo dùng thư mục mẫu, cần kiểm tra danh sách ghim thực tế trên Windows.</sub>

## What's new in v2.6.9 — Export & File Dialogs / Có gì mới

- **Verified MP3 export** — Select a destination, export a real decodable MP3, and see its exact full path and size. Existing valid MP3 streams are remuxed without lossy re-encoding; invalid caches fall back to original playable audio. Files are never overwritten.
- **Save receipt** — Open the saved MP3 in Explorer (select the file), open its folder, or copy its path. Keep the dialog open after saving; creating an additional copy within the same dialog requires confirmation. Default to the Windows Music known folder when no export location was saved.
- **In-app file browser** — The Duyệt/Browse controls for MP3 export and model location, local song import and Sound Analyzer share a modal inside ChordStudio. Navigate local drives and common folders, filter, enter a path and create a folder. Escape cancels the topmost dialog. The optional native file picker and startup/storage-location chooser remain OS dialogs.
- **Grid** — The continuous grid from v2.6.8 and all analysis engines remain unchanged.

- **Lưu MP3 đã xác minh** — Chọn thư mục đích, xuất MP3 thật có thể giải mã và hiện đường dẫn đầy đủ cùng dung lượng. Giữ luồng MP3 hợp lệ nếu có; cache lỗi dùng lại audio gốc có thể phát. Không ghi đè file cũ.
- **Xác nhận lưu** — Hiện đúng file trong Explorer, mở thư mục hoặc sao chép đường dẫn. Hộp thoại giữ nguyên sau khi lưu; hỏi trước khi tạo bản sao tiếp theo trong cùng hộp thoại. Nếu chưa chọn nơi lưu, ưu tiên thư mục Music thực tế của Windows.
- **Hộp thoại Duyệt tùy chỉnh** — Dùng chung modal trong ChordStudio cho lưu MP3, chọn thư mục model, nhập bài local và Sound Analyzer. Có ổ đĩa, thư mục nhanh, tìm kiếm, nhập đường dẫn và tạo thư mục. Escape đóng hộp thoại trên cùng. Trình chọn native tùy chọn và chọn nơi cài/dữ liệu lúc khởi động vẫn dùng hệ điều hành.
- **Bảng hợp âm** — Giữ nguyên lưới liên tục 2.6.8 và các bộ phân tích.

| Verified export / Lưu MP3 | In-app file browser / Duyệt file |
| --- | --- |
| ![MP3 receipt](docs/images/export-mp3-dark.png) | ![Custom picker](docs/images/file-picker-dark.png) |

<sub>UI demonstrations with anonymized Windows example paths. / Ảnh minh họa với đường dẫn Windows ví dụ.</sub>

## v2.6.8 — Continuous Grid (historical / bản trước)

- **Continuous grid** — Every real beat occupies exactly one equal-sized cell. Rows fill from left to right, including irregular bars, pickups and estimated section cuts. Only the final row may be incomplete.
- **Section labels** — The left ribbon still shows the section active at the first beat of a row. A section that starts mid-row has a small colored label on its exact starting beat. Downbeat lines remain at the detected beat; no artificial beats, stretched cells or extra blank rows.
- **Playback** — Saved analyses, chord edits, timestamps, MIDI, original library keys and playback indices are unchanged. No re-analysis is required for this display fix.

- **Bảng hợp âm liên tục** — Mỗi phách thật chiếm đúng một ô đồng đều. Xếp kín từ trái sang phải, kể cả nhịp bất thường, phách lấy đà hoặc điểm chia đoạn. Chỉ hàng cuối bài có thể chưa đủ ô.
- **Nhãn phân đoạn** — Giữ dải nhãn dọc bên trái theo phân đoạn tại phách đầu hàng. Nếu Intro/Verse/Chorus bắt đầu giữa hàng, nhãn màu nhỏ hiện tại đúng ô bắt đầu. Vạch đầu nhịp vẫn ở đúng phách, không thêm phách giả, kéo giãn ô hay tạo hàng trống.
- **Phát nhạc** — Giữ nguyên dữ liệu đã lưu, chỉnh sửa hợp âm, thời điểm phát, MIDI, tông gốc và chỉ số đang phát. Không cần phân tích lại vì lỗi hiển thị.

![Continuous grid / Bảng hợp âm liên tục](docs/images/grid-continuous-dark.png)

## v2.6.7 — Grid Stability (historical / bản trước)

- **Grid** — Every real beat occupies exactly one column, including irregular measures and section cuts. Long measures wrap without widening the entire grid. Unused space can remain at row ends.
- **Playback** — Original timestamps, beat indices, section labels, edits and MIDI are unchanged. Held chords and N.C. keep their existing meaning. The original key remains visible in the library.

- **Bảng hợp âm** — Mỗi phách thật chiếm đúng một cột, kể cả ô nhịp bất thường hoặc điểm chia đoạn. Ô nhịp quá dài tự xuống hàng, không làm rộng cả bảng. Cuối hàng có thể còn khoảng trống.
- **Phát nhạc** — Giữ nguyên thời gian, chỉ số phách, nhãn phân đoạn, chỉnh sửa hợp âm và MIDI. Ô giữ hợp âm, N.C. và tông gốc trong thư viện vẫn hoạt động như trước.

![Irregular beat grid — v2.6.7 demo](docs/images/grid-irregular-dark.png)

## v2.6.6 — Chord Grid & Keys (historical / bản trước)

- **Grid / Bảng hợp âm** — Real beat cells fill each irregular measure without adding playback steps. Các ô thật lấp kín từng ô nhịp, giữ nguyên thời điểm phát. Ô có viền nhưng không có chữ là phách giữ hợp âm trước. N.C. nghĩa là không nhận diện được hợp âm.
- **Library / Thư viện** — The sidebar and local results show the original estimated key, independent of transpose. Tông gốc hiển thị theo dạng C, F#m. Dấu — cho biết chưa có tông đáng tin cậy.

## v2.6.5 — Soft Contrast

- **Dark theme / Giao diện tối** — Softer chord cell borders. Giảm độ sáng của viền ô thường, giữ nguyên ô đang phát và vạch đầu nhịp.

## v2.6.4 — Chord Grid & Keys

- **Chord grid / Bảng hợp âm** — Clearer cell outlines retain the existing layout and playback highlight. Viền ô rõ hơn, giữ nguyên vị trí phách và màu ô đang phát.
- **Analysis / Dò & căn nhịp** — Rounded preset, guidance, engine status and calibration panels. Bo tròn khung chọn nhanh, hướng dẫn, trạng thái engine và căn chỉnh độ trễ.
- **Scrolling / Cuộn trang** — Amber scrollbars adapt to the light and dark themes. Thanh cuộn dọc dùng sắc hổ phách theo giao diện sáng hoặc tối.

## v2.6.3 — Soft Controls

- **Controls / Điều khiển** — Selectors and buttons now use the same inset shading as Transpose and Capo. Nút, menu thả xuống và ô hợp âm dùng bóng lõm một phía, bỏ viền sáng phía dưới.
- **Scrolling / Thanh cuộn** — Rounded seek and volume handles, consistent scrollbars across the workspace and dialogs. Thanh tua, âm lượng và thanh cuộn đồng bộ hai giao diện sáng/tối.
- **Dialogs / Hộp thoại** — Click outside Settings or YouTube to dismiss. Bấm bên ngoài để đóng. Kéo từ trong ra ngoài không đóng hộp thoại. Các yêu cầu bắt buộc của trình cài vẫn chờ câu trả lời.
- **Music tools and website / Công cụ và website** — Updated Pitch Calculator, Circle of Fifths and bilingual landing page. Xem thẻ Công cụ trong phần ảnh minh họa trên website.

## v2.6.2 — Library & Motion

- **Library / Thư viện** — Slide the sidebar in or out. Visible songs load cached YouTube thumbnails or artwork embedded in MP3/WAV files. Thư viện trượt khi mở và đóng. Bài cũ cũng có thể lấy ảnh bìa khi hiện trong danh sách.
- **History / Lịch sử** — Reuse or delete the last 12 submitted YouTube searches in this profile. Bấm từ khóa để tìm lại, dấu × để xóa từng mục hoặc Xóa tất cả để dọn lịch sử. Video dài hơn 30 phút có chú thích cạnh nút Phân tích.
- **Motion / Hiệu ứng** — Recessed chord cells, animated piano keys, dialog exits and storage refresh. Ô hợp âm và nút điều khiển có chiều sâu. Thanh điều hướng trên cùng giữ nguyên.

## v2.6.1 — Soft Motion

- **Playback / Phát nhạc** — Rounded beat highlights follow the player. Hover over a cell to preview its position. Ô đang phát bo tròn theo phách. Rê chuột để làm nổi ô muốn chọn.
- **Search / Tìm kiếm** — Local matches fade in. YouTube shows a loading indicator, then results with separate Watch and Analyze actions. Kết quả hiện dần. Nút Xem mở video trong tab mới, nút Phân tích mở tùy chọn nhập bài.
- **Startup / Khởi động** — Choose standalone, WebView2 or browser in the bilingual Windows dialog. Chọn cửa sổ độc lập, WebView2 hoặc trình duyệt trong hộp thoại Việt/Anh.
- **Chord grid / Bảng hợp âm** — Clearer cell outlines retain the existing layout and playback highlight. Viền ô rõ hơn, giữ nguyên vị trí phách và màu ô đang phát.
- **Analysis / Dò & căn nhịp** — Rounded preset, guidance, engine status and calibration panels. Bo tròn khung chọn nhanh, hướng dẫn, trạng thái engine và căn chỉnh độ trễ.
- **Scrolling / Cuộn trang** — Amber scrollbars adapt to the light and dark themes. Thanh cuộn dọc dùng sắc hổ phách theo giao diện sáng hoặc tối.

## v2.6.3 — Soft Controls

- **Controls / Điều khiển** — Animated dropdowns on compatible Chromium builds. The app respects reduced motion. Hiệu ứng menu phụ thuộc trình duyệt và cài đặt giảm chuyển động của hệ thống.

## A workspace for music production

ChordStudio giúp bạn nghe, dò hợp âm, theo dõi nhịp và kiểm tra cao độ sample trên máy tính. Không cần tài khoản; kết quả là ước lượng để kiểm tra bằng tai, không phải bản chép nhạc tuyệt đối.

| Chords & rhythm | Sound Analyzer |
| --- | --- |
| BTC, ChordNet, LV-Chordia | Basic Pitch / ONNX, CREPE full (optional AI) |
| Beat This! final0 + CASM (experimental), QM Vamp | Auto / Mono / Poly, DSP fallback |
| Beat-aligned grid, section strips, live piano | Pitch blobs, measured contours, root/key candidates |
| Local files, authorized YouTube media, MIDI | Zoom, pan, seek, DAW-style Space |

![Pitch viewer](docs/images/sound-dark.png)

<sub>Actual application UI captured with test fixtures / DSP sample output; not a neural-model accuracy benchmark.</sub>

## Quick start / Bắt đầu

1. Download `ChordStudio_v2.6.10.exe` for Windows 10/11 x64. Select a storage folder; if needed, approve automatic private Python 3.12 and audio-library setup. Internet is required for first setup; no system-wide Python installation or PATH edits are intended. Choose English or Vietnamese and a window mode.
2. In **Settings → Engine**, install or verify BTC and Beat This!; use a verified engine. Select **Apply** on the recommended configuration if appropriate.
3. Open a song or authorized YouTube video. Review the chord grid and export MIDI when needed.
4. For Sound Analyzer, install Basic Pitch and CREPE full under **Pitch / Sound Analyzer**, then choose AI-first. Use Mono for vocals or bass and Poly for chords. The app reports actual method and fallbacks.

| Engine | Job | Device / setup |
| --- | --- | --- |
| BTC | Default chord recognition | CPU, separate install |
| ChordNet | Alternative chords | CPU / verified compatible GPU |
| LV-Chordia | Alternative chords | Verified CPU / supported device |
| Beat This! final0 | Beats and downbeats | Separate install, verified device |
| CASM | Experimental beat decoding | Optional enhancement |
| QM Vamp / Local BPM | Rhythm fallback | Optional tool / built in |
| Basic Pitch | Polyphonic notes and pitch bends | CPU, separate ONNX environment |
| TorchCREPE full | Monophonic pitch | CPU, separate environment |
| DSP (YIN / spectral dictionary) | Offline fallback, low sub-bass | Built in |

See [installation details](guides/MODEL_SETUP.md). First setup and downloads may need internet. Weights are not bundled. Sound Analyzer supports up to 600 s / 300 MiB; key may be indeterminate even when the root pitch is clear.

## Storage & model choice / Dung lượng

- Settings → Storage shows logical managed file sizes, a segmented usage bar, model/tool sizes, runtime, songs, profiles, app cache, logs and free space by drive. Refresh recalculates measured values.
- Before installation, model cards show approximate download and installed CPU environment ranges. Actual usage depends on dependencies, caches and GPU variant. Basic Pitch uses an optional separate Python 3.10 runtime; choose DSP if you do not want it.
- Delete individual app-managed engines with confirmation; reused external folders remain protected. Manage saved songs and playback video cache from the same storage area. Original external media and exported files are not removed.
- Sound Analyzer shows duration, note count, distinct pitches, peak/RMS dBFS and analysis sample rate even when no stable pitch is found. Short pitched shots have a lower minimum note duration. Key is not invented for silence or noise.

![Storage overview — test data](docs/images/storage-dark.png)

![Short pitched sample — real DSP test](docs/images/sound-metrics-dark.png)

## Screenshots / Ảnh minh họa · v2.6.10

Ảnh chụp dùng dữ liệu minh họa. Sound Analyzer chạy DSP trên tệp WAV thử nghiệm. / Demo data is shown. The pitch views use DSP measurements from test WAV files.

| Light workspace | Model management |
| --- | --- |
| ![Light](docs/images/analysis-light.png) | ![Settings](docs/images/settings-dark.png) |
| **Library** | **Chord reference** |
| ![Library](docs/images/library-dark.png) | ![Reference](docs/images/catalog-dark.png) |

| **Beat settings** | **Music tools** |
| --- | --- |
| ![Beat settings](docs/images/calibration-dark.png) | ![Music tools](docs/images/tools-dark.png) |

[Desktop 1920 × 1080](docs/images/desktop-1920.png) · [Mobile](docs/images/mobile.png)

## Repository

```text
ChordStudio/
├── app/           Python application, browser workspace, version metadata
├── docs/          GitHub Pages (EN / VI), screenshots, assets, notices
├── guides/        Model setup, documentation, release and test notes
├── scripts/       Payload builder and safe layout migration
├── tests/         Python and browser regression tests
├── launcher/      New Go Windows launcher and icon resource builder
├── .github/       New Windows build workflow
├── version.json   Compatibility mirror for existing build tooling
├── requirements.txt
├── CHANGELOG.md
└── README.md
```

This source ZIP is based on the complete tracked v2.6.6 snapshot of the upstream repository, verified against its Git tree entries. It does not include Git history, model weights or local data. Preserve the repository history, license and any unrelated files. Follow [publishing instructions](guides/PUBLISH.md); use migration dry-run before removing old root modules.

## Development

```bash
python -m pip install -r requirements.txt
python app/desktop.py
python -m unittest discover -s tests -p 'test_*.py'
```

For Windows build tooling, see [PUBLISH.md](guides/PUBLISH.md). Read [validation limits](guides/TEST_REPORT.md) and [third-party notices](docs/THIRD_PARTY.md). Optional model licenses apply separately. Use only media you are authorized to save. ChordStudio is independent and is not affiliated with Chordify or Melodyne.

## Acknowledgements

ChordStudio by dat514 is an independent project inspired by ChordFlask and [Chordify](https://chordify.net/), developed with assistance from ChatGPT. See [third-party notices](docs/THIRD_PARTY.md) and [model sources](guides/MODEL_SETUP.md). No affiliation is implied.
