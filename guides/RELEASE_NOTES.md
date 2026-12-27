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
