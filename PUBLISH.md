# ChordStudio v2.3.2 — Push, GitHub Pages, Google & Bing

## 1. Đưa source lên GitHub

Giải nén **ChordStudio_2_3_2_Source.zip** vào thư mục checkout của repository `dat514/ChordStudio`. Các file `README.md`, `version.json`, `web/`, `docs/`, `.github/` phải nằm ngay gốc repo. Giữ lại LICENSE của repo và mọi file xác minh Google/Bing đã có; không xóa thư mục `.git`. Không push file EXE, model weights, runtime, nhạc cá nhân hay token bí mật. `.gitignore` không loại các file đã được Git theo dõi từ trước. Kiểm tra `git status` và diff trước khi commit.

```powershell
git status
git add .
git diff --cached --stat
git commit -m "Release ChordStudio v2.3.2 with website"
git push origin main
```

Nếu nhánh mặc định của bạn không phải `main`, dùng tên nhánh thực tế. Không force-push. Nếu dùng GitHub Desktop, Review changes > Commit > Push origin.

## 2. Bật Pages (chỉ làm một lần)

Mở https://github.com/dat514/ChordStudio/settings/pages. Chọn **Build and deployment > Source: Deploy from a branch > Branch: main > Folder: /docs > Save**. Nếu repo không phải main thì chọn nhánh đúng. Không chọn /(root) vì `index.html` nằm trong docs. Kiểm tra Actions > pages build and deployment; khi thành công, mở:

- English: https://dat514.github.io/ChordStudio/
- Tiếng Việt: https://dat514.github.io/ChordStudio/vi.html
- Sitemap: https://dat514.github.io/ChordStudio/sitemap.xml

Các lần push sau vào nhánh này tự cập nhật Pages. Không cần Node/npm hoặc host Python; GitHub Pages chỉ chạy website giới thiệu. Phân tích audio chạy trong EXE local, không chạy trên Pages.

## 3. Phát hành EXE riêng

Mở https://github.com/dat514/ChordStudio/releases/new. Tag `v2.3.2`, tên `ChordStudio v2.3.2`. Upload file EXE riêng và đổi tên asset thành **ChordStudio.exe**. Publish Release ổn định (không draft/prerelease). Nút Download trên README và website có đường dẫn dự phòng cố định:

https://github.com/dat514/ChordStudio/releases/latest/download/ChordStudio.exe

Website cũng đọc API Latest Release để tìm asset EXE tương thích. Không đăng source zip làm EXE. Kiểm thử EXE trên Windows trước khi phát hành; bản nhỏ cần Internet để chuẩn bị Python runtime lần đầu. Workflow Windows Build hỗ trợ thử đóng gói runtime để chạy offline.

## 4. Google Search Console

1. Mở https://search.google.com/search-console/ và đăng nhập bằng tài khoản của bạn.
2. Add property > **URL prefix**, nhập đúng `https://dat514.github.io/ChordStudio/` (không chọn Domain vì bạn không quản lý DNS github.io).
3. Chọn HTML file. Tải file xác minh Google cung cấp, giữ nguyên tên và nội dung, đặt vào thư mục **docs/** trong checkout. Ví dụ `docs/google<token>.html` (chỉ là ví dụ, phải dùng file thật). Commit và push. Kiểm tra địa chỉ chính xác Search Console yêu cầu đã mở được công khai, rồi Verify. Giữ file này ở mọi lần cập nhật sau. Nếu dùng HTML tag thì chèn meta thật vào head của `docs/index.html` và `docs/vi.html`.
4. Trong Sitemaps, nhập `sitemap.xml` dưới URL-prefix rồi Submit.
5. URL Inspection: nhập URL trang English và Vietnamese lần lượt, Request indexing. Nếu báo lỗi, kiểm tra Live URL, canonical, noindex và status HTTP.

Google không bảo đảm lập chỉ mục hoặc xếp hạng ngay; theo dõi báo cáo Page indexing và Performance. Không dùng nội dung hay đánh giá giả để SEO.

## 5. Bing Webmaster Tools

Mở https://www.bing.com/webmasters/about, Sign in. Chọn Add a site > Import from Google Search Console (nếu đã xác minh ở bước 4). Chọn đúng property ChordStudio, đồng ý cấp quyền và Import. Nếu chọn Add manually, dùng URL-prefix như trên, rồi xác minh bằng file BingSiteAuth.xml hoặc meta tag thật theo màn hình Bing. Đặt file vào docs/ và push nếu Bing yêu cầu địa chỉ thuộc /ChordStudio/. Giữ nguyên file xác minh. Sitemaps > Submit sitemap: `https://dat514.github.io/ChordStudio/sitemap.xml`. URL Inspection/URL Submission: kiểm tra và gửi cả hai URL. Bing có thể tự import sitemap từ Search Console. Không cần gửi lại liên tục.

## 6. SEO có sẵn

Hai trang HTML tĩnh có title, mô tả bản địa hóa, canonical, hreflang đối ứng, sitemap, Open Graph, Twitter card và JSON-LD SoftwareApplication (không đánh giá giả). Nút EN/VI chuyển đổi nội dung và lưu tùy chọn. `docs/robots.txt` được xuất bản tại /ChordStudio/robots.txt nhưng bot chỉ đọc robots.txt ở gốc origin (`https://dat514.github.io/robots.txt`); nếu có quyền quản lý repo user-site dat514.github.io, có thể thêm Sitemap ở gốc đó. Gửi sitemap trực tiếp vẫn là cách phù hợp khi chỉ sở hữu project-site. Không cần tạo robots.txt ở gốc repo ChordStudio vì Pages lấy /docs.

## 7. English quick start

Extract the source ZIP into the existing repository checkout; preserve `.git`, your existing license, and site verification files. Push to your default branch. Enable Pages from that branch and `/docs`. Publish the separately downloaded EXE as `ChordStudio.exe` in a stable `v2.3.2` Release. Verify the URL-prefix property in Google Search Console, submit `/ChordStudio/sitemap.xml`, request indexing of both localized URLs, and import that property into Bing Webmaster Tools. Do not commit credentials or model weights. Neither publishing nor indexing has been performed on your behalf.

Official references: [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [Google verification](https://support.google.com/webmasters/answer/9008080), [Google indexing](https://support.google.com/webmasters/answer/10351509), [Bing verification](https://www.bing.com/webmasters/help/add-and-verify-site-12184f8b), [Bing sitemaps](https://www.bing.com/webmasters/help/Sitemaps-3b5cf6ed).


## Native preview builds

Use the new **Build Native GPUI Preview (Windows x64)** workflow. See [NATIVE.md](NATIVE.md). The workflow is preconfigured for Windows x64 only. Use Run workflow on the default branch and download the artifact after a successful build. Do not change the current stable download link until the native package passes testing.
