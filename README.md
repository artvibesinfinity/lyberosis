# Lyberosis – bản copy tĩnh của lyberosis.asia

`public/` là bản copy của cửa hàng Haravan https://lyberosis.asia, gồm toàn bộ trang, ảnh, CSS và JS (ảnh, CSS, JS lấy từ hstatic.net).
Mở được trên mọi host tĩnh biết phục vụ `/a` từ `a.html`, ví dụ Cloudflare, GitHub Pages hoặc Caddy.

Chỉ để xem. Giỏ hàng, thanh toán, tìm kiếm và đăng nhập chạy trên máy chủ Haravan nên không dùng được ở bản copy.
`robots.txt` chặn Google để bản copy không trùng nội dung với trang thật.

Cập nhật lại bản copy:

    rm -rf public && python3 mirror.py public
