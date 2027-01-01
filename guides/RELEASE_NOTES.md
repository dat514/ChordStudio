# ChordStudio v2.6.9 — Export & File Dialogs

- **Verified MP3 export** — Select a destination, export a real decodable MP3, and see its exact full path and size. Existing valid MP3 streams are remuxed without lossy re-encoding; invalid caches fall back to original playable audio. Files are never overwritten.
- **Save receipt** — Open the saved MP3 in Explorer (select the file), open its folder, or copy its path. Keep the dialog open after saving; creating an additional copy within the same dialog requires confirmation. Default to the Windows Music known folder when no export location was saved.
- **In-app file browser** — The Duyệt/Browse controls for MP3 export and model location, local song import and Sound Analyzer share a modal inside ChordStudio. Navigate local drives and common folders, filter, enter a path and create a folder. Escape cancels the topmost dialog. The optional native file picker and startup/storage-location chooser remain OS dialogs.
- **Grid** — The continuous grid from v2.6.8 and all analysis engines remain unchanged.

- **Lưu MP3 đã xác minh** — Chọn thư mục đích, xuất MP3 thật có thể giải mã và hiện đường dẫn đầy đủ cùng dung lượng. Giữ luồng MP3 hợp lệ nếu có; cache lỗi dùng lại audio gốc có thể phát. Không ghi đè file cũ.
- **Xác nhận lưu** — Hiện đúng file trong Explorer, mở thư mục hoặc sao chép đường dẫn. Hộp thoại giữ nguyên sau khi lưu; hỏi trước khi tạo bản sao tiếp theo trong cùng hộp thoại. Nếu chưa chọn nơi lưu, ưu tiên thư mục Music thực tế của Windows.
- **Hộp thoại Duyệt tùy chỉnh** — Dùng chung modal trong ChordStudio cho lưu MP3, chọn thư mục model, nhập bài local và Sound Analyzer. Có ổ đĩa, thư mục nhanh, tìm kiếm, nhập đường dẫn và tạo thư mục. Escape đóng hộp thoại trên cùng. Trình chọn native tùy chọn và chọn nơi cài/dữ liệu lúc khởi động vẫn dùng hệ điều hành.
- **Bảng hợp âm** — Giữ nguyên lưới liên tục 2.6.8 và các bộ phân tích.

Download `ChordStudio_v2.6.9.exe` for Windows 10/11 x64. The bootstrap build needs Internet on first setup. Verify export and Explorer on the target Windows machine before publishing. See [test report](TEST_REPORT.md).
