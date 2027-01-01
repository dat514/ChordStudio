# ChordStudio v2.6.10 — Explorer File Browser

Windows 10/11 x64 · Changes since v2.6.9

## Tiếng Việt

- **Quick Access** — Đọc danh sách thư mục cục bộ từ Windows Explorer, gồm thư mục đã ghim và thư mục thường dùng mà Explorer cung cấp. Giữ thứ tự, hỗ trợ làm mới; không sửa danh sách ghim. Nếu Shell không đọc được, các vị trí chuẩn và ổ đĩa vẫn sử dụng được.
- **Lọc định dạng** — Khi duyệt nơi lưu MP3, hiển thị các MP3 có sẵn cùng tên, định dạng và dung lượng. Các file này chỉ để xem, không ghi đè. Khi mở nhạc, lọc audio/video hoặc từng đuôi như MP3, WAV, FLAC, M4A, MP4, WebM. Chế độ chọn thư mục có thể xem tất cả file.
- **Điều hướng Explorer** — Quay lại, Tiến tới, Thư mục cha, Làm mới, tìm kiếm, nhập đường dẫn và tạo thư mục. Quick Access, vị trí chuẩn và ổ đĩa có vùng cuộn độc lập để không che các mục khác.
- **Giữ giao diện chính** — Giữ nguyên bảng hợp âm liên tục, màu sắc, animation, các model, dữ liệu người dùng và chức năng xuất MP3 đã xác minh từ bản trước. Hộp thoại vẫn nằm trong app, hỗ trợ sáng/tối.
- Đồng bộ README cũ, hướng dẫn Việt/Anh, website, hai ảnh demo hộp thoại, version và workflow. Giữ lịch sử changelog, Google Search Console, Bing, robots và sitemap.

## English

- **Quick Access** — Read local filesystem folders exposed by Windows Explorer, including pinned and frequent folders, in Explorer order. Refresh on demand; no pin changes. Standard places and drives remain available if the Shell query fails.
- **File type filters** — Preview existing MP3 files, extensions and sizes when choosing an MP3 destination. Preview-only folder selection never overwrites existing files. Filter media by audio/video or supported extension; folder mode can show all files.
- **Navigation** — Back, Forward, Up, Refresh, editable path, search and folder creation. Independently scrolling sidebar sections keep common places and drives accessible.
- **Preserved workspace** — Continuous chord grid, themes, animation, analysis engines, user data and verified MP3 export remain intact.
- Update the existing bilingual documentation, website, two picker screenshots and Windows build metadata. Preserve verification files and changelog history.

## Validation / Kiểm thử

- 85/85 Python tests passed (11 additional cases compared with v2.6.9).
- Chromium integration passed on four viewports, with Quick Access response mocked, real local HTTP file listing, type filters, navigation history, refresh, folder creation, real MP3 export, duplicate confirmation and Sound Analyzer selection.
- 240 legacy grid cases plus 2,440 continuous grid cases (499,951 source cells) passed.
- Bilingual website checks passed (11 preview tabs, theme, download target and 390 px layout).
- Windows x64 EXE cross-compiled. Actual Windows Shell Quick Access enumeration and WebView2 appearance need target-PC testing. No remote publication was performed.

---

# ChordStudio v2.6.9 — Export & File Dialogs

01/01/2027 · Windows 10/11 x64 · Changes since v2.6.8

## Tiếng Việt

- **Lưu MP3 đã xác minh** — Chọn thư mục đích, xuất MP3 thật có thể giải mã và hiện đường dẫn đầy đủ cùng dung lượng. Giữ luồng MP3 hợp lệ nếu có; cache lỗi dùng lại audio gốc có thể phát. Không ghi đè file cũ.
- **Xác nhận lưu** — Hiện đúng file trong Explorer, mở thư mục hoặc sao chép đường dẫn. Hộp thoại giữ nguyên sau khi lưu; hỏi trước khi tạo bản sao tiếp theo trong cùng hộp thoại. Nếu chưa chọn nơi lưu, ưu tiên thư mục Music thực tế của Windows.
- **Hộp thoại Duyệt tùy chỉnh** — Dùng chung modal trong ChordStudio cho lưu MP3, chọn thư mục model, nhập bài local và Sound Analyzer. Có ổ đĩa, thư mục nhanh, tìm kiếm, nhập đường dẫn và tạo thư mục. Escape đóng hộp thoại trên cùng. Trình chọn native tùy chọn và chọn nơi cài/dữ liệu lúc khởi động vẫn dùng hệ điều hành.
- **Bảng hợp âm** — Giữ nguyên lưới liên tục 2.6.8 và các bộ phân tích.
- Cập nhật README Việt/Anh từ bản cũ, website, ảnh demo và workflow build; giữ file xác minh Google/Bing, sitemap, robots và lịch sử.

## English

- **Verified MP3 export** — Select a destination, export a real decodable MP3, and see its exact full path and size. Existing valid MP3 streams are remuxed without lossy re-encoding; invalid caches fall back to original playable audio. Files are never overwritten.
- **Save receipt** — Open the saved MP3 in Explorer (select the file), open its folder, or copy its path. Keep the dialog open after saving; creating an additional copy within the same dialog requires confirmation. Default to the Windows Music known folder when no export location was saved.
- **In-app file browser** — The Duyệt/Browse controls for MP3 export and model location, local song import and Sound Analyzer share a modal inside ChordStudio. Navigate local drives and common folders, filter, enter a path and create a folder. Escape cancels the topmost dialog. The optional native file picker and startup/storage-location chooser remain OS dialogs.
- **Grid** — The continuous grid from v2.6.8 and all analysis engines remain unchanged.
- Update bilingual README and website, new UI previews, version metadata and build workflow; preserve verification files and release history.

## Validation

- 74 Python tests passed, including 11 new export and file-browser tests. Browser integration test exercised real local HTTP endpoints and FFmpeg, nested modal, folder navigation, create, cancellation, receipt, duplicate confirmation, Explorer request (OS dispatch mocked), four viewport sizes and actual Sound Analyzer DSP. Windows-specific behavior still requires Windows testing. The exact reason for the previously reported missing file has not been confirmed on the user’s machine.

---

# ChordStudio v2.6.8 — Continuous Grid

29/12/2026 · Windows 10/11 x64 · Changes since v2.6.7

## Tiếng Việt

- Sửa tận gốc lỗi khoảng trống lớn ở giữa bài: trước đây v2.6.7 buộc cả ô nhịp hoặc phân đoạn mới xuống hàng, làm bỏ phí các cột còn lại. Bây giờ phách được xếp liên tục theo thứ tự, chỉ xuống hàng khi đã đủ số cột. Chỉ hàng cuối bài có thể chưa đủ ô.
- Giữ mỗi phách thật đúng một ô, chiều rộng và chiều cao đồng đều. Không kéo giãn ô, chèn phách giả hoặc tạo hàng đệm ở ranh giới phân đoạn.
- Vạch đầu nhịp giữ nguyên phách được nhận diện. Dải Intro/Verse/Chorus bên trái thể hiện phân đoạn tại đầu hàng; nếu đoạn mới bắt đầu giữa hàng, nhãn màu nhỏ nằm ở đúng ô bắt đầu, bên dưới tên hợp âm. Trên màn hình hẹp, nhãn được rút gọn để không che chữ.
- Không thay đổi dữ liệu phân tích, thời gian phát, hợp âm gốc, chỉnh sửa, MIDI, N.C., ô giữ hợp âm hay tông gốc trong thư viện. Bài đã phân tích dùng ngay bố cục mới, không cần phân tích lại.
- Cập nhật README chính từ v2.6.7, giữ toàn bộ lịch sử cũ; đồng bộ hướng dẫn Việt/Anh, GitHub Pages, metadata, link tải, ảnh demo, phiên bản launcher và workflow Windows. Giữ nguyên favicon, Google Search Console, BingSiteAuth.xml, robots.txt và sitemap.

## English

- Fix the remaining row-end gaps inside a song. Every real beat is placed in a continuous row-major grid, independent of irregular bar lengths or section boundaries. Only the final row can be incomplete.
- Retain uniform cell dimensions, original downbeat positions, section ribbons and exact mid-row section markers. Do not invent beats or change timing, analysis results, edits, MIDI or library keys.
- Update existing bilingual documentation, website, screenshots, release metadata and Windows build workflow; preserve site verification files and historical changelog.

## Validation / Kiểm thử

- 2,440 continuous-layout cases checked 499,951 source cells, plus 240 prior grid cases. No interior empty slots, stretched cells or displaced beat/section indices.
- Reproduced the screenshot's 266-cell count and 65.22 BPM in a synthetic irregular timeline: v2.6.7 left 38 unused positions before the final row and 5 spacer rows; v2.6.8 left none.
- Five distinct audio inputs (two full-length files and three excerpts/previews) were decoded and analyzed using the offline DSP feature/beat routines, then tested with their original and irregular-downbeat stress timelines. These are not BTC/Beat This inference tests. Audio files are not bundled.
- Chromium: 80 layouts across 10 synthetic timelines and 5 audio-derived timelines plus irregular variants; 15,824 rendered cells; 2,512 active-cursor probes; maximum width/height spread 0.016/0.000 px; no interior holes, overlaps of section markers with chords/rests or JS errors.
- 63 Python tests passed. Existing workspace suite passed at six viewport sizes, with WAV/WebM playback controls, navigation, library and dialogs. Both website languages, nine preview tabs, theme switching and mobile layout passed.
- Windows x64 EXE cross-compiled from the updated Go launcher with verified app payload. Windows execution, actual affected audio, optional AI models and first-run setup are still unverified. Test on your Windows machine before publishing. No remote commit, release or Pages deployment was performed.

---

# ChordStudio v2.6.7 — Grid Stability

29/12/2026 · Windows 10/11 x64 · Changes since v2.6.6

## Tiếng Việt

### Sửa lỗi bảng hợp âm
- Sửa lỗi một số ô phách bị rộng gấp đôi hoặc hơn khi số phách thực tế trong ô nhịp khác nhịp đã chọn. Bản 2.6.6 chia các cột dự phòng cho số phách thật; bản 2.6.7 bỏ cơ chế kéo giãn đó, mỗi phách chiếm đúng một cột.
- Giữ số cột theo mật độ hiển thị và kích thước cửa sổ. Ô nhịp bất thường dài hơn hàng tự xuống hàng, không làm thay đổi chiều rộng cả bảng.
- Các phách trong cùng hàng nằm liên tiếp, không thêm ô phách giả hoặc ô có thể tua tới sai thời điểm. Phần dư cuối hàng hoặc cuối phân đoạn có thể để trống để giữ các ô nhịp và nhãn phân đoạn.
- Giữ nguyên thứ tự phách, mốc phát, vạch đầu nhịp, Intro/Verse/Chorus, ô đang phát, chỉnh sửa hợp âm, N.C., ô giữ hợp âm và dữ liệu MIDI. Không thay thuật toán AI nhận diện hợp âm; không cần phân tích lại chỉ vì lỗi hiển thị. Tông gốc trong thư viện của v2.6.6 vẫn giữ nguyên.

### Website, mã nguồn và phát hành
- Cập nhật README chính từ README v2.6.6; giữ nội dung cũ và lịch sử changelog, thêm mục Grid Stability. Đồng bộ hướng dẫn tiếng Việt/English, release notes và phiên bản hiển thị.
- Đồng bộ GitHub Pages tiếng Việt/English, mô tả SEO, dữ liệu có cấu trúc, cache assets và link tải EXE; chụp lại 12 ảnh demo có sẵn và thêm ảnh demo nhịp bất thường. Giữ nguyên favicon, sitemap, robots.txt, Google Search Console và BingSiteAuth.xml.
- Cập nhật metadata app, launcher Go, tên EXE và workflow Windows cho v2.6.7. Thêm bài test hồi quy kích thước ô; sửa kiểm tra website cũ dùng phiên bản và đường dẫn ảnh lỗi thời.

## English

- Fixed oversized beat cells in irregular measures and at section boundaries. Every source beat occupies exactly one grid column. Overlong measures wrap within the existing responsive column count; unused row-end space is not a seek target.
- Original beat timestamps, chord edits, cursor, barlines, estimated sections, rests, held chords, MIDI and original library keys are preserved. No AI model changes or re-analysis required for this display fix.
- Updated existing bilingual README, website metadata and release links, refreshed demo screenshots and added an irregular-beat preview. Preserved site verification files and existing assets.
- Synchronized version metadata, Windows launcher and build workflow; added regression tests for uniform cells.

## Verification / Kiểm thử

- 63 Python unit tests passed.
- 240 JavaScript layout cases plus regular 4/4 regression passed (3/4, 4/4, 6/4 grid settings; subdivisions and row capacities; short/long/empty measures and section cuts).
- Chromium: 125 real cells in an irregular fixture, including a 33-beat measure, passed at 1440, 1024 and 390 px. No overlaps, duplicate positions, internal gaps or wrong active indices; measured width and height spreads were 0 px in the fixture.
- Workspace browser suite passed at six viewport sizes, including real WAV/WebM playback controls, library, themes, storage controls and dialog bounds.
- Sound Analyzer and storage tests passed with real DSP WAV samples and local inventory. Both website languages, all nine preview tabs, theme switching and mobile layout passed.
- Windows x64 PE executable successfully cross-compiled from updated Go source. Not signed or executed on Windows; actual user recording, optional neural inference and clean-machine bootstrap are not verified here.

The full source ZIP is based on the tracked GitHub `main` snapshot at `1babec6d6bc2606c240ddf97f9b16ae450e5a221` (v2.6.6), verified against all root Git tree entries including subtree hashes. No models, runtime, user library, Git history or EXE are included in the source ZIP. GitHub connection is read-only; no remote commit, release or Pages deployment was performed. Exact v2.6.7 download links become valid after publishing the matching Release asset.

---

# ChordStudio v2.6.6 — Chord Grid & Keys

27/12/2026 · Windows 10/11 x64

## Tiếng Việt

- Sửa khoảng hở trong hàng khi số phách giữa các vạch đầu nhịp khác với nhịp đã chọn hoặc khi ranh giới đoạn cắt ngang ô nhịp. Các ô thật được giãn theo số cột cần dùng. Không thêm phách giả, không sửa hợp âm, thời gian phát, dữ liệu chỉnh sửa hoặc MIDI.
- Ô có viền nhưng không có chữ vẫn là phách giữ hợp âm trước. N.C. nghĩa là chưa nhận diện được hợp âm. Phần dư ở cuối hàng hoặc cuối đoạn có thể trống để đoạn tiếp theo bắt đầu ở hàng mới.
- Thư viện và kết quả tìm bài đã phân tích hiển thị tông gốc ước lượng. C là Đô trưởng, F#m là Fa thăng thứ. Có thể nhập tên tông để tìm bài. Dịch tông và capo không đổi tông đã lưu.
- Bài cũ thiếu tông trong thông tin tóm tắt sẽ đọc lại kết quả phân tích trên máy. Nếu không có tông xác định, hiển thị dấu —.

## English

- Irregular measures now distribute their columns across real beat cells. No artificial beats or timing changes. Blank bordered cells still indicate held chords.
- The sidebar and analyzed-song results show searchable original keys. Missing metadata falls back to the saved analysis without modifying the recording or running inference again.

## Verification / Kiểm thử

63 Python tests passed. Chromium verified 87 source cells at 1440, 1024 and 390 px, including active-cell mapping and gaps within rows. The workspace suite passed at six viewport sizes. Tests used fixtures rather than the recording shown in the screenshot.

EXE x64 build chéo từ Linux, chưa ký số và chưa chạy trên Windows. Chưa đăng lên GitHub hoặc GitHub Pages.

---

# ChordStudio v2.6.5 — Soft Contrast

27/12/2026 · Windows 10/11 x64

Giảm độ sáng viền ô hợp âm thường trong giao diện tối từ `#515963` xuống `#373E46`. Giữ độ dày 1 px, nền ô, ô đang phát, vạch đầu nhịp, hiệu ứng rê chuột và giao diện sáng.

Dark mode now uses subtler borders for inactive chord cells. The playback highlight, downbeats, hover state, cell dimensions and light theme are unchanged.

61 Python tests passed. Chromium verified the rendered border color and grid preview. Windows x64 executable cross-built on Linux, unsigned and not run on Windows. GitHub and Pages have not been updated online.

---

# ChordStudio v2.6.4 — Soft Contrast

27/12/2026 · Windows 10/11 x64 · Từ v2.6.3

## Tiếng Việt

- Bo góc 17 px cho sáu khung trong Dò & căn nhịp, gồm chọn nhanh, hướng dẫn engine, hai phần gợi ý nhịp, trạng thái engine và căn chỉnh độ trễ. Áp dụng cùng kiểu cho các khung hướng dẫn, cảnh báo playlist, tiến trình và chi tiết lưu trữ.
- Thanh cuộn dọc dùng màu hổ phách trên nền tối và nâu hổ phách trên nền sáng. Cập nhật màu thanh cuộn trên website.
- Ô hợp âm có viền 1 px rõ hơn. Vạch đầu nhịp vẫn nổi bật và ô đang phát giữ màu vàng. Không đổi kích thước ô, thứ tự phách, đồng bộ phát nhạc hay model.
- Cập nhật README, mô tả và ảnh minh họa trên web Việt/Anh.

## English

Rounded analysis and guidance panels, theme-aware amber scrollbars and clearer one-pixel chord outlines. Beat positions, timing and analysis engines are unchanged.

## Kiểm thử / Verification

61 Python tests passed. Chromium checks covered six viewport sizes, both themes, computed panel radii and scrollbar colors. Screenshots were inspected with scrollbars visible. The Windows x64 executable was cross-built on Linux and is unsigned. It has not been run on Windows. YouTube checks use fixtures. GitHub and GitHub Pages have not been published.

---

# ChordStudio v2.6.3 — Soft Controls

27/12/2026 · Windows 10/11 x64 · Cập nhật từ v2.6.2

## Giao diện ứng dụng

- Hiển thị, Tên nốt, Nhạc cụ và Kiểm tra dùng cùng nền và bóng lõm phía trên như cụm Dịch tông và Capo. Bỏ vệt sáng ở cạnh dưới của nút và ô hợp âm. Giữ nguyên thanh điều hướng trên cùng.
- Menu thả xuống có khung bo tròn và viền màu hổ phách cho mục đã chọn trên trình duyệt hỗ trợ CSS base-select. Trình duyệt cũ dùng danh sách chọn của hệ thống.
- Bo tròn tay nắm thanh tua, âm lượng, độ trễ và thu phóng. Đồng bộ thanh cuộn của bảng hợp âm, thư viện, cột phát nhạc, YouTube và Cài đặt.
- Bo góc các khung chọn nốt, bàn phím, kết quả và nút thử nhanh của Pitch Calculator. Các thẻ thông tin Circle of Fifths dùng nền lõm đồng bộ.
- Bấm bên ngoài để đóng Cài đặt, tìm YouTube và các hộp thoại cho phép hủy. Kéo từ bên trong ra ngoài rồi thả không đóng hộp thoại. Bấm ngoài hộp xác nhận tương đương Hủy. Câu hỏi bắt buộc của trình cài vẫn chờ trả lời.

## Website Việt / Anh

- Dùng màu than, kem và hổ phách của ứng dụng cho hai giao diện. Làm mới nút, bộ chọn ngôn ngữ, thẻ tính năng, mục tải xuống và phần xem trước.
- Bổ sung thẻ Công cụ. Ảnh bảng hợp âm đổi theo giao diện sáng/tối khi đang xem bảng hợp âm.
- Giữ tệp xác minh Google và Bing, robots.txt, sitemap và các liên kết hiện có. Liên kết tải v2.6.3 có hiệu lực sau khi đăng bản phát hành.

## English

- Selects, verification buttons and chord cells share the upper inset shadow of the transpose and capo controls. Rounded slider handles and matching scrollbars extend across the app.
- Pitch Calculator and Circle of Fifths use rounded panels. Supported browsers also render the themed dropdown list.
- Clicking outside dismissible dialogs cancels them. Drags from inside and mandatory installer prompts remain protected.
- The bilingual landing page uses the desktop palette and recessed controls, with a Tools preview and theme-aware chord grid screenshots.

## Verification / Kiểm thử

- 61 Python tests passed. Chromium checks include matching computed styles in both themes, dismissal, drag handling, confirmation cancellation, required prompts, WAV/WebM playback, navigation and responsive layouts. YouTube tests use fixtures.
- Windows x64 GUI cross-build on Linux. Unsigned, chưa chạy trực tiếp trên Windows. Chưa thử YouTube trực tuyến, chưa phát hành lên GitHub hoặc GitHub Pages.

---

# ChordStudio v2.6.2 — Library & Motion

27/12/2026 · Windows 10/11 x64 · Cập nhật từ v2.6.1

## Tiếng Việt

- **Thư viện** trượt khi mở và đóng. Menu ba chấm thu lại khi đóng. Hộp thoại mờ dần khi thoát trên trình duyệt hỗ trợ chuyển tiếp display và overlay.
- **Điều khiển** dùng kiểu nhấn chìm cho ô hợp âm, các cụm nút phù hợp trong trình phát, tìm kiếm, cài đặt và công cụ. Ô đang phát vẫn có nền vàng. Giữ nguyên thanh điều hướng trên cùng, phím đàn chuyên dụng và vị trí các phách.
- **Piano** nhấn và nhả từng phím khi đổi hợp âm. Các nốt chung giữ nguyên. Cài đặt giảm chuyển động của hệ thống vẫn có hiệu lực.
- **Lưu trữ** có vòng chờ, vệt sáng khi đang đo và hiệu ứng hiện kết quả. Các con số là kết quả đo thực tế.
- **YouTube** hiện lần lượt từng kết quả. Nút Phân tích bị mờ có giải thích ngay trong hàng và chú thích khi rê chuột. Giữ giới hạn 30 phút. Video 90 phút hiện 1h30p.
- **Lịch sử** giữ tối đa 12 truy vấn YouTube đã gửi, kể cả liên kết, trong hồ sơ trình duyệt hiện tại. Bấm để tìm lại, × để xóa một mục hoặc Xóa tất cả để dọn danh sách.
- **Ảnh bìa** cho bài mới và bài cũ. Khi bài xuất hiện, ảnh thu nhỏ YouTube được lấy theo mã video từ i.ytimg.com và lưu trong thư mục bài hát. Ảnh nhúng được FFmpeg đọc tại máy từ MP3/WAV có hỗ trợ. Nếu thiếu ảnh hoặc không tải được, ứng dụng dùng biểu tượng nốt nhạc. Không sửa file nguồn.
- Cập nhật README, hướng dẫn Việt/Anh, mô tả website và ảnh minh họa. Giữ nguyên engine phân tích, thuật toán đồng bộ, Google/Bing, robots và sitemap.

## English

- Animated sidebar, dialog and song menu exits, individual piano keys and storage scans. Recessed controls now include the chord grid. The top navigation bar is unchanged.
- Staggered YouTube results, hour-aware durations and disabled action explanations. The 30-minute limit remains. Repeat or remove up to 12 submitted queries stored in this browser profile.
- On-demand artwork for new and existing songs. Video IDs are used to fetch thumbnails from i.ytimg.com. Local embedded artwork is decoded offline with FFmpeg. Originals stay intact.
- Refreshed bilingual guides, README, website copy and demo screenshots.

## Verification / Kiểm thử

61 Python tests passed, including embedded MP3/WAV artwork, missing covers and mocked YouTube caching. Chromium tests cover real WAV/WebM playback, history persistence and deletion, long-video handling, storage state, sidebar transitions and keyboard highlights. Search results and YouTube thumbnail requests were simulated.

EXE x64 được build chéo trên Linux, chưa ký số và chưa chạy trên Windows. Chưa kiểm thử dịch vụ YouTube trực tiếp hoặc suy luận model AI thật. Lần cài đầu cần mạng để tải runtime nếu thiếu. Model tải riêng. Liên kết GitHub v2.6.2 hoạt động sau khi đăng bản phát hành.

---

# ChordStudio v2.6.1 — Soft Motion

Windows 10/11 x64 · 27/12/2026 · Based on the supplied v2.6.0 source

## Tiếng Việt

- Bảng hợp âm giữ nguyên vị trí phách, vạch đầu ô nhịp và nhãn đoạn. Ô đang phát bo tròn, sáng lên ngay khi đổi phách. Rê chuột để làm nổi từng ô. Tên hợp âm, dịch tông và capo có hiệu ứng khi giá trị thay đổi.
- Thanh Bảng hợp âm / Thế bấm và cụm nút cộng trừ dùng nền bo tròn liền khối. Làm mềm khung thông tin, bảng điều khiển, vùng thả file và danh sách bài hát.
- Khi lọc thư viện hoặc tìm bằng Ctrl+K, các hàng kết quả hiện dần. Tìm trên YouTube có vòng chờ, hiệu ứng hiện kết quả và nút Xem có biểu tượng phát. Thay từ khóa sẽ bỏ trạng thái chờ của truy vấn cũ.
- Menu chọn mở và đóng có hiệu ứng trên trình duyệt hỗ trợ CSS base-select. Các trình duyệt khác giữ menu gốc. Có hiệu ứng khi kéo file, nhập tìm kiếm và phân tích. Tôn trọng cài đặt giảm chuyển động.
- Cửa sổ WPF mới có ba thẻ, nút đổi tiếng Việt/Anh và hiệu ứng hiện dần. Giữ lựa chọn mặc định là cửa sổ độc lập. Nếu WPF không mở được, ứng dụng dùng WinForms dự phòng.
- Cập nhật README, hướng dẫn, mô tả web và ảnh minh họa. Giữ nguyên tệp xác minh Google, Bing, robots và sitemap. Giữ nguyên mã phân tích, đồng hồ phát, API và định dạng dữ liệu.

## English

- Rounded playback highlight, hover fades and value changes for the live chord, transpose and capo. Existing beat positions and section labels are preserved.
- Updated view tabs, steppers, panels, file drop feedback and dropdown motion on browsers supporting CSS base-select. Reduced motion is respected.
- Staggered local and YouTube results, loading indicator and a dedicated Watch link. Typing another query clears the previous busy state.
- Bilingual WPF launch cards with the existing standalone default, WebView2 and browser options. WinForms remains available as a fallback.
- Updated documentation, site copy and example screenshots. Analysis, playback timing, API, storage and search verification files are unchanged.

## Build and testing / Kiểm thử

- 58 Python tests passed. Chromium checks used fixture data for search and actual WAV/WebM playback. The video test waits for the asynchronous playback indicator before checking its value.
- Windows x64 GUI cross-build on Linux. Unsigned. The Windows chooser, clean installation, live YouTube service and AI model inference still require Windows or live-service testing.
- EXE chưa ký số và chưa chạy trực tiếp trên Windows. Lần đầu có thể cần Internet để tải runtime riêng và các gói phụ thuộc. Model tải riêng. Liên kết tải v2.6.1 trên web có hiệu lực sau khi đăng bản phát hành GitHub.

---

# ChordStudio v2.6.0 — Soft UI Update

Changes since **v2.5.2**.

## New / Mới
- Soft theme for both light and dark mode, using the logo colours (amber, charcoal, ivory): rounded panels, raised buttons that press in.
  Giao diện mềm mại theo màu logo cho cả sáng và tối: khung bo tròn, nút nổi lún xuống khi bấm.
- Matching line icons replace the remaining text glyphs (theme, library, settings, drop zone).
  Thay các ký hiệu chữ còn lại bằng icon nét đồng bộ.
- Waveform, live piano and player deck follow the theme. Gentle entrance and hover motion, turned off when the system asks for reduced motion.
  Sóng nhạc, phím đàn và khung phát theo màu mới. Hoạt ảnh nhẹ, tự tắt khi hệ thống yêu cầu giảm chuyển động.

## Changed files / Tệp thay đổi
- Added `app/web/soft.css`, `app/web/soft-icons.js`.
- Version 2.6.0 in `app/web/index.html`, `app/web/app.js`, both `version.json`, launcher, build script, `Build-EXE.bat`, build workflow, docs and website.

## Unchanged / Không đổi
- Analysis engines, server API, stored data and layout of the workspace.

## Validation / Kiểm thử
- 57 Python tests passed.
- Screenshots checked in Chromium with test data, light and dark.
- `tests/browser_workspace.py` stops at the video playback check (line 71), the same as on the untouched v2.5.2 source in this Linux environment. Checks after that line did not run.
- Windows x64 EXE cross-built with Go on Linux. It is unsigned and has not been run on Windows.


---

# ChordStudio v2.5.2 — Studio, Pitch & Storage Update

Cumulative update from v2.4.0, including the v2.5.0 beta and v2.5.1–2.5.2 hotfixes.

## New / Mới
- Restored LV-Chordia alongside BTC (default) and ChordNet. Added Beat This! final0 with optional experimental CASM.
- Added Basic Pitch ONNX for polyphonic notes and TorchCREPE full for monophonic pitch; DSP (YIN and harmonic dictionary) stays available.
- Read-only Melodyne-inspired pitch view with note blobs, pitch contours, Hz/cents, zoom, pan and DAW-style Space playback.
- Sound Analyzer now reports duration, note count, distinct pitches, peak/RMS dBFS and analysis sample rate even when no stable pitch is found. Short pitched one-shots receive duration-adaptive note filtering.
- Bilingual startup selector (English / Tiếng Việt) with saved language, ChordStudio branding and three launch modes.
- New Windows x64 Go launcher with private runtime bootstrap, consent, pinned SHA-256 verification and reuse of existing data/runtime. No system-wide Python installation intended; Internet is needed for first setup.
- Engine model guides explain strengths, limitations, suitable material and device support. Estimated download and installed sizes are displayed before installation.
- Settings → Storage shows total managed bytes, segmented usage bar, per-engine sizes, drive free space, runtime, application cache, song data, tools, profiles and logs. Refresh recalculates the inventory. Delete managed models or songs/video cache with confirmation; reused external folders are protected.
- Updated bilingual README, GitHub Pages, SEO, favicon links, app icon resources, source structure and Windows build workflow.

## Fixed / Sửa lỗi
- Fixed pip `option progress-bar: invalid choice: 'raw'` by selecting a progress mode supported by the installed pip; resume incomplete model environments.
- Replaced the compatibility-repacked launcher that Windows could refuse with a freshly compiled Windows x64 launcher.
- Passed application ICO to the native window and set ChordStudio AppUserModelID to address the Python icon issue; actual Windows taskbar icon still needs verification.
- Fixed Sound Analyzer API `name 'external_engines' is not defined` (affected both AI and DSP).
- Re-enable Sound Analyzer controls after failed requests; report actual AI/DSP method and visible fallback diagnostics.
- Refresh capability state after model installation/verification; no intended app restart required for refreshed engine availability.
- Improved short sample pitch detection and distinguish a genuine no-pitch result from a failed request. Do not invent major/minor keys for one note or silence.
- Addressed local-audio chord seek drift with normalized PCM playback/analysis timeline, single seek owner and stable score labels. Re-analyze older affected local tracks if needed.
- Improved bounded engine menus, state-aware install buttons, library search/export, playback controls and interface transitions.

## Setup / Cài đặt
- Windows 10/11 x64. Download `ChordStudio_v2.5.2.exe`, choose storage and approve private runtime setup if requested. Optional AI models are downloaded separately, not included in the EXE.
- Keep existing Models, runtime and library. Basic Pitch may request a separate legacy Python 3.10 runtime; other supported engines use isolated environments. WebView2 is experimental; standalone Edge/Chrome is recommended.
- Storage estimates are planning ranges including dependencies, not exact download sizes. The app does not scan the entire disk or delete arbitrary system files.

## Validation before publishing / Kiểm thử trước khi đăng
- 57 Python tests passed (including real local HTTP DSP requests, short pitched/silent samples, model install compatibility, and managed storage accounting).
- Chromium UI tests through a real HTTP bridge passed: D# 80 ms WAV, silence, storage Refresh after a file change. Test screenshots use synthetic audio and test storage files, not an AI accuracy benchmark.
- Windows x64 Go cross-build and embedded payload checks passed. This build is unsigned. No clean Windows installation, actual AI inference or WebView2 execution was available in the build environment. The user reported successful Basic Pitch package installation on the preceding hotfix, not a completed neural inference test.
- Retest the exact sample that previously failed and first-run bootstrap on a clean Windows PC before marking the release stable. If either fails, publish as a draft/prerelease or withhold publication.


---

# ChordStudio v2.5.0 — Studio & Pitch AI Update

Changes since **v2.4.0** (stable).

## AI engines

- Restore LV-Chordia alongside BTC (default) and ChordNet. Reuse compatible legacy MID installs; verify all five checkpoints and inference before marking Ready.
- Add Beat This! `final0` and optional experimental CASM post-processing for beat/downbeat tracking. Keep QM Vamp and the built-in Local BPM fallback.
- Add optional **Basic Pitch (ONNX)** for polyphonic note and pitch-bend recognition and **TorchCREPE full** for monophonic pitch tracking. Both are managed, CPU-based engines with isolated Python environments and inference verification. AI-first Sound Analyzer uses verified engines; DSP remains available and handles very low sub-bass. Model downloads are separate.

## Sound Analyzer

- Auto, monophonic and polyphonic analysis modes; AI-first or DSP preference. Report the actual method and fallback warnings.
- Pitch blobs and measured pitch contours in a read-only, Melodyne-inspired viewer. Root note, frequency, cents and candidate keys are distinct results. Do not force a major/minor key from one note or ambiguous FX.
- Raise sample limits to 600 seconds and 300 MiB, with analysis progress. Add zoom, pan, fit, custom sliders and scrollbars.
- Space controls the active sample, with DAW-style return to the last explicit seek point; no accidental song playback.

## Playback & score

- Address fractional beat boundaries, competing seeks, song switching, A–B loop interactions and decoder readiness. Keep one playback cursor and stable printed chord labels.
- Use the same normalized PCM audio timeline for local audio-only analysis and playback; retain original media for export. Existing songs may require reanalysis if their saved beat timing came from the old path. PCM cache consumes extra disk space.
- Preserve the square chord grid, vertical section strips, actual beat/downbeat timestamps and prominent barlines. Held cells stay blank while the live chord/piano display changes.
- Preserve sharp notation in FL Studio mode, chord labels, key and transposition. Section and key estimates still need musical review.

## Interface & desktop

- Redesigned workspace, compact transport, video play/pause overlay, fullscreen, larger live chord and persistent animated piano keys.
- Revised independent startup mode chooser (WebView2, Edge/Chrome app window or normal browser), app branding, favicon and Windows EXE icon. Improved WebView setup and fallback diagnostics.
- Four settings tabs; accessible custom dropdowns, bounded engine popovers, long path wrapping and protected deletion. Remove automatic artwork search; existing saved artwork remains.
- Lightweight UI transitions, pressed/hover states, responsive layouts and reduced-motion support. Playback markers use media time without delayed decorative animation.
- Update checker separates local version/channel from GitHub stable releases. Privately distributed builds are not GitHub releases.

## Source & documentation

- Application grouped under `app/`, bilingual GitHub Pages in `docs/`, guides in `guides/`, build helpers in `scripts/`, tests in `tests/`.
- Updated README, official v2.5.0 download target, favicon, feature descriptions and screenshots. Runtime paths inside the launcher payload remain compatible.
- Migration helper backs up superseded root source; preserve original Go launcher, GitHub Actions, licenses and user data.

## Validation and release notes

44 Python tests passed, including DSP audio, PCM normalization and mocked neural integration. Chromium tests covered real sample audio/video controls, seek boundaries, rapid seeks, library actions, responsive dialogs and pitch interaction using synthetic or fixture analysis data. These results are not an accuracy benchmark.

The Windows EXE is a compatibility repack of the verified v2.4.0 launcher, with a new payload, a small startup-mode dispatch patch and updated icon resources. No fresh Go build, signing or Windows/WebView2 validation was possible here. Optional AI installers and real inference still require Windows verification; DNS blocked package/model downloads. Source ZIP is a full application update overlay, **not a complete upstream Git clone**. No GitHub release has been uploaded. Publish only after testing the affected local audio files and verifying optional engines on the target PC.

---

# ChordStudio v2.4.0 — AI Engine & Workflow Update

**Compared with:** [v2.3.5 — Major Update](https://github.com/dat514/ChordStudio/releases/tag/v2.3.5) (`a6a0be0`).
**Release basis:** user-approved v2.3.13 TEST. Promoted to v2.4.0 for the official release; release filename is `ChordStudio_v2.4.0.exe`.

## English

### AI engines and installation
- Replace Low/Mid/Ultra chord modes with BTC (default, CPU) and ChordNet (alternative). Retire Chordino/Local chord detection, LV-Chordia and ChordFormer from new analysis. Preserve historical library labels and existing data; optional cleanup of managed ChordFormer files.
- Keep QM Vamp for tracked beats and built-in Local BPM for regular beat grids. Do not confuse rhythm tools with chord models.
- Restore BTC analysis and verification; install or reuse ChordNet's dedicated model environment. GPU choices are restricted to verified compatible devices, with CPU-first installation.
- Fix Sonic Annotator CSV option incompatibility and parse both filename-prefixed and filename-free output. Verify actual engine functionality before reporting readiness.
- Distinguish missing, partial, installed/unverified and ready; state-aware install/repair/verify/delete controls, green status dot, clear errors, and actual byte-based per-file progress. Show downloaded bytes without percentage if size is unknown. Separate cache/extract/prepare/verify phases.
- Display on-disk usage for each active chord model and QM Vamp, including Sonic Annotator and local Vamp install archives; total usage and separate retired-ULTRA usage. Protect other engine folders during deletion.

### Chord grid and song structure
- Preserve tracked beat timestamps and align barlines to downbeats rather than forcing every beat to a fixed tempo. Snap close chord boundaries without erasing genuine mid-bar chord changes; repeat only where needed and leave continuation cells blank.
- Follow individual beats with the cursor rather than holding it over multiple fast beats. Keep original timing for audio and export where applicable.
- Add estimated Intro, Verse, Chorus and numbered sections, with slim vertical color labels in the left margin and visual separation between sections. Structure labels are heuristic, not guaranteed ground truth.
- Refine spacing, colors, contrast and responsive light/dark interface.

### Library, playback and tools
- Display the actual analysis model for every saved song when known, with model-aware search and historical names for older entries.
- Add per-song three-dot actions for saving MP3, deleting entries and cleaning video cache, targeting the selected song rather than the current player. Confirm destructive actions; preserve exports outside managed data.
- Click cover art or video to play/pause without restarting playback; keep synchronization with the chord grid.
- Enable continuous drag-to-seek on the read-only Sound Analyzer Piano Roll and waveform, including during playback and after zoom/scroll. Note click still seeks to its start.

### YouTube
- Integrate song title/URL search and improve video/audio selection. Prefer playable combined formats, optionally mux adaptive audio/video with FFmpeg, or continue with audio-only analysis.
- Support updating yt-dlp/EJS and compatible JavaScript runtime tooling, with Deno setup when required.
- Detect playlist links in both UI and API; warn before any download, offer single-video selection when possible, reject playlist-only imports.
- Explain HTTP 403/no-format errors and direct users to the helper update or authorized local files. No guarantee that any particular video can be downloaded.

### Documentation and release
- Replace TEST release notes with release metadata; align UI version and web cache keys with 2.4.0.
- Update bilingual README, model setup, publishing guide, website, screenshots and SEO metadata to match the active engine set. Include the new beat-structure module in the Go launcher payload build manifest.
- Keep the existing Windows launcher and private runtime workflow; release is the small network-bootstrap EXE.

## Tiếng Việt

### Model và cài đặt
- Chỉ giữ **BTC (mặc định)** và **ChordNet**. Bỏ Low/Chordino, LV-Chordia và ChordFormer khỏi lựa chọn nhận diện hợp âm mới. Giữ dữ liệu bài cũ và tên model lịch sử; có dọn ChordFormer cũ theo xác nhận.
- QM Vamp và Local BPM tiếp tục đảm nhiệm dò nhịp; không phải model hợp âm.
- Nối lại BTC vào luồng phân tích và xác minh; thêm ChordNet với môi trường riêng. Chỉ chọn GPU khi runtime tương thích và đã xác minh thành công.
- Sửa lỗi tham số CSV của Sonic Annotator; đọc CSV có/không cột tên file.
- Trạng thái model rõ ràng, chấm xanh READY, nút cài/sửa/kiểm tra/xóa theo tình trạng. Hiện phần trăm tải dựa trên byte của file; nếu thiếu tổng dung lượng chỉ hiện số byte, không tạo phần trăm giả. Phân biệt cache, giải nén, cài và inference.
- Hiện dung lượng thực tế của BTC, ChordNet, QM Vamp (gồm Sonic Annotator và gói cài lưu cục bộ), tổng và phần ChordFormer cũ riêng.

### Bảng hợp âm
- Giữ mốc phách được dò, căn vạch đậm theo đầu ô nhịp; không ép nhịp thay đổi thành BPM cố định. Đặt hợp âm chính tại phách đầu khi phù hợp, giữ hợp âm chuyển giữa ô nhịp; ô giữ để trống.
- Con trỏ theo từng phách. Nhận diện cấu trúc bài hát ước lượng; nhãn Intro, Verse, Chorus dọc ngoài mép trái, có màu riêng và số thứ tự. Giao diện sáng sủa và thoáng hơn.

### Thư viện và playback
- Library hiện model đã dùng, tìm kiếm theo bài/model; menu ba chấm lưu MP3, xóa bài và dọn cache video đúng bài được chọn.
- Bấm ảnh bìa/video để phát hoặc tạm dừng đúng vị trí.
- Piano Roll và waveform giữ chuột kéo vạch phát liên tục, hỗ trợ khi đang phát hoặc tạm dừng, zoom/cuộn vẫn đúng thời gian. Click nốt vẫn tua tới đầu nốt.

### YouTube và tài liệu
- Cải thiện lựa chọn định dạng và fallback audio-only; cập nhật yt-dlp/EJS/Deno. Cảnh báo link playlist và chỉ phân tích một video; thông báo lỗi 403/không có format rõ ràng.
- Cập nhật README Việt/Anh, hướng dẫn engine, web GitHub Pages, ảnh minh họa, thông tin SEO và quy trình đóng gói. EXE bỏ nhãn TEST, nâng phiên bản lên v2.4.0.

## Known limitations / Giới hạn

- User approved the 2.3.13 TEST behavior. The small release EXE retains its launcher; Windows execution, real BTC/ChordNet inference, external YouTube downloads and GPU performance have not been independently verified in the packaging environment.
- BTC is CPU-only in the app. ChordNet GPU requires a compatible environment and verified inference. No automatic NVIDIA/AMD runtime installer or DirectML.
- Model weights, private Python, third-party plugins and user data are not bundled. First setup may require the network. Actual recognition and section-label accuracy vary by audio; screenshots use demo data.
- Source package is an application-source overlay for the existing repository, not a complete cloned history or native launcher source checkout. Keep upstream launcher, CI and existing licenses; use the documented build process.
