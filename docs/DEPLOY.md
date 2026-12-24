# ChordStudio website / Website giới thiệu

## Publish with GitHub Pages

1. Copy this `docs/` folder to the root of `dat514/ChordStudio`, preserving existing third-party notices and `images/`.
2. Commit and push to your default branch (`main`, or the branch you use).
3. In GitHub repository **Settings → Pages**, select **Deploy from a branch**, choose that branch and **/docs**, then Save.
4. After GitHub publishes the site, visit `https://dat514.github.io/ChordStudio/`.

No npm, Node.js, server or separate build is required. `index.html`, `site.css`, `site.js` and `assets/` are all static. The site retrieves metadata from `https://api.github.com/repos/dat514/ChordStudio/releases/latest`; the fallback direct link expects the release asset to be named `ChordStudio.exe`. The alternate Release link always opens GitHub. Publish a stable release, not a draft/prerelease. No automatic installation or download runs on the site.

## Tiếng Việt

1. Chép thư mục `docs/` vào repo `dat514/ChordStudio`, giữ lại các file giấy phép/thông báo thư viện và `images/` đã có.
2. Push lên nhánh mặc định, ví dụ `main`.
3. Vào **Settings → Pages → Deploy from a branch → main → /docs → Save**.
4. Khi Pages đã triển khai, mở `https://dat514.github.io/ChordStudio/`.

Không cần npm hay server. Nút tải đọc Latest Release; nếu API không phản hồi, nút trỏ tới asset cố định `ChordStudio.exe`. Nên đặt tên EXE này ở mọi Release. Ảnh chụp app dùng dữ liệu thử nghiệm; trang không phân tích audio trực tiếp. EN/VI và theme chỉ được lưu bằng localStorage trên trình duyệt.

## SEO / Google & Bing

English: https://dat514.github.io/ChordStudio/ — Tiếng Việt: https://dat514.github.io/ChordStudio/vi.html. Both pages include static localized text, reciprocal hreflang, canonical URLs, Open Graph, a software JSON-LD description and an indexable sitemap.

After publishing, verify your URL-prefix property in [Google Search Console](https://search.google.com/search-console/) and add the site in [Bing Webmaster Tools](https://www.bing.com/webmasters/). Submit `https://dat514.github.io/ChordStudio/sitemap.xml`, inspect both URLs, then request indexing. Add each real verification token/file if required; none is fabricated here. The project-level robots.txt is not authoritative for the GitHub Pages domain: only `https://dat514.github.io/robots.txt` can control crawling for that origin. If you control the user-site repository, add the Sitemap directive there too. Ranking and search/address-bar suggestions are not guaranteed.

## Native GPUI preview — Windows x64

The site still links to the stable Classic Windows EXE and uses labeled Classic screenshots. The separate [native build workflow](https://github.com/dat514/ChordStudio/actions/workflows/native-preview.yml) is Windows x64 only. Native binaries and screenshots have not been verified; do not replace the stable download with an untested preview.

Trang web vẫn tải bản Classic ổn định. Nút build native mở GitHub Actions, chỉ build Windows x64. Chưa có ảnh demo native thực tế.
