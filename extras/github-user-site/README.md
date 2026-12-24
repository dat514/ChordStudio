# Optional GitHub user-site favicon / Favicon ở gốc tên miền

These files are not the project website. They are optional for the separate repository `dat514/dat514.github.io`. If you already publish a personal site there, preserve it and decide whether the ChordStudio icon should represent the whole hostname. Google allows one search favicon per hostname.

Nếu muốn dùng logo ChordStudio cho cả `dat514.github.io`, đặt `favicon.png` trong thư mục đang được GitHub Pages xuất bản của repo `dat514/dat514.github.io`, rồi chèn dòng trong `head-snippet.html` vào `<head>` của trang chủ gốc. Không chép đè trang chủ hoặc các file xác minh đã có. Nếu chưa có repo user-site, tạo repo public tên `dat514.github.io`, có thể đổi tên `index.example.html` thành `index.html` nếu repo mới hoàn toàn và chỉ dành cho ChordStudio, chép favicon và bật Pages ở repo đó. Có thể thêm `Sitemap: https://dat514.github.io/ChordStudio/sitemap.xml` vào robots.txt ở gốc mà không xóa chỉ thị hiện có.

Check `https://dat514.github.io/` and `https://dat514.github.io/favicon.png`, then use Google Search Console to request recrawling of the root URL. Add and verify a root URL-prefix property if necessary. The project-path property does not cover the root. If other projects need separate Google favicons/site names, consider a dedicated custom domain/subdomain instead. A search favicon is not guaranteed.

Official guidance: https://developers.google.com/search/docs/appearance/favicon-in-search
