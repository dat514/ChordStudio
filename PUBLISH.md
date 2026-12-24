# ChordStudio v2.3.5 — Push, GitHub Pages, Google & Bing

## 1. Đưa source lên GitHub

Giải nén **ChordStudio_2_3_3_Source.zip** vào thư mục checkout của repository `dat514/ChordStudio`. Các file `README.md`, `version.json`, `web/`, `docs/`, `.github/` phải nằm ngay gốc repo. Giữ lại LICENSE của repo và mọi file xác minh Google/Bing đã có; không xóa thư mục `.git`. Không push file EXE, model weights, runtime, nhạc cá nhân hay token bí mật. `.gitignore` không loại các file đã được Git theo dõi từ trước. Kiểm tra `git status` và diff trước khi commit.

```powershell
git status
git add .
git diff --cached --stat
git commit -m "Release ChordStudio v2.3.5 with website"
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

Mở https://github.com/dat514/ChordStudio/releases/new. Tag `v2.3.5`, tên `ChordStudio v2.3.5`. Upload file EXE riêng và đổi tên asset thành **ChordStudio.exe**. Publish Release ổn định (không draft/prerelease). Nút Download trên README và website có đường dẫn dự phòng cố định:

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

Extract the source ZIP into the existing repository checkout; preserve `.git`, your existing license, and site verification files. Push to your default branch. Enable Pages from that branch and `/docs`. Publish the separately downloaded EXE as `ChordStudio.exe` in a stable `v2.3.5` Release. Verify the URL-prefix property in Google Search Console, submit `/ChordStudio/sitemap.xml`, request indexing of both localized URLs, and import that property into Bing Webmaster Tools. Do not commit credentials or model weights. Neither publishing nor indexing has been performed on your behalf.

Official references: [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [Google verification](https://support.google.com/webmasters/answer/9008080), [Google indexing](https://support.google.com/webmasters/answer/10351509), [Bing verification](https://www.bing.com/webmasters/help/add-and-verify-site-12184f8b), [Bing sitemaps](https://www.bing.com/webmasters/help/Sitemaps-3b5cf6ed).

## 8. Quay về bản Windows một EXE (từ Native Preview)

Nếu đã push bản Rust trước đó, cần xóa các file đã theo dõi vì giải nén ZIP không tự xóa file cũ. Chạy trong checkout ChordStudio, kiểm tra `git status` trước và sau:

```powershell
git rm -r --ignore-unmatch native
git rm --ignore-unmatch .github/workflows/native-preview.yml native_bridge.py scripts/package_native.py tests/test_native_bridge.py NATIVE.md
```

Không xóa `.git`, `docs/`, LICENSE, file xác minh Google/Bing hoặc dữ liệu người dùng. Giải nén source mới đè lên checkout, sau đó `git add .`, `git diff --cached --stat`, commit và push. Vào [Build Windows EXE](https://github.com/dat514/ChordStudio/actions/workflows/windows-build.yml), Run workflow trên main. `offline: true` nhúng runtime nếu build thành công; `false` tạo EXE nhỏ tự tải runtime một lần. Artifact chứa một EXE, giải nén rồi test. Không cần Rust/Cargo.

## 9. Favicon, tên website và tìm kiếm

- Hai trang dùng favicon PNG 96×96 ở `docs/favicon.png`, cùng logo SVG trong header. Sau khi Pages deploy, kiểm tra https://dat514.github.io/ChordStudio/favicon.png.
- Google chỉ hỗ trợ một favicon và một site name trên mỗi hostname, không tách theo subdirectory `/ChordStudio/`. Nếu muốn ChordStudio đại diện cho `dat514.github.io`, xem `extras/github-user-site/README.md` và thêm favicon vào trang gốc của repo `dat514/dat514.github.io` (nếu quản lý repo đó); không ghi đè homepage hiện có. Có thể dùng tên miền/subdomain riêng nếu muốn nhận diện độc lập.
- Sau khi deploy, dùng URL Inspection > Test live URL > Request indexing cho `/ChordStudio/` và `/ChordStudio/vi.html`. Nếu cập nhật favicon ở gốc, kiểm tra và yêu cầu crawl cả URL gốc với property phù hợp. Sitemap có ngày sửa thực tế; không cần gửi liên tục.
- GitHub About: website `https://dat514.github.io/ChordStudio/`; mô tả gợi ý: `Free Windows chord detector, BPM and key finder, sample pitch analyzer and MIDI export for FL Studio.` Topics: `chord-detection`, `music-analysis`, `bpm`, `pitch-detection`, `midi`, `fl-studio`, `windows`.
- Các title, mô tả, tác giả dat514, nội dung tĩnh, canonical, hreflang, Open Graph và JSON-LD đã đồng bộ. Không dùng meta keywords nhồi từ khóa, đánh giá giả hay cam kết top Google.

Tham khảo: [Google favicon](https://developers.google.com/search/docs/appearance/favicon-in-search), [Google site name](https://developers.google.com/search/docs/appearance/site-names), [Google SEO starter guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide).

## 10. Tìm kiếm bằng cụm từ tiếng Việt và tiếng Anh

Trang chủ EN/VI đã có title, mô tả, tên thay thế `Chord Studio` trong JSON-LD, hướng dẫn dò hợp âm bài hát, giải thích về lựa chọn thay thế Chordify, phân tích sample và xuất MIDI. Các nội dung hiển thị công khai cho người đọc, không nhồi meta keywords hay tạo trang cửa ngõ. Sau khi đẩy thay đổi, giữ nguyên sitemap và gửi yêu cầu lập chỉ mục cho hai URL chính; không cần đăng ký lại property. Trong Search Console > Performance > Search results > Queries, theo dõi các truy vấn như `ChordStudio`, `Chord Studio`, `dò hợp âm`, `app dò hợp âm`, `tool dò hợp âm`, `chord detector`, `Chordify alternative` và các truy vấn liên quan FL Studio. Chord và Chordify là truy vấn rất rộng/cạnh tranh; không bảo đảm xuất hiện hoặc đạt vị trí cụ thể. Cập nhật GitHub About với mô tả phù hợp, và giữ các liên kết website trong README.

Bản SEO này chỉ thay đổi website, README, hướng dẫn và bài kiểm thử; không thay đổi version app hoặc cần build lại EXE. Giữ nguyên file xác minh và LICENSE đã có trên repo.
