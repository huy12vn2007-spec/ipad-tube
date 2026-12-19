# Tube cho iPad cũ (iPad 3 / iOS 9)

Trang web tĩnh để xem YouTube trên iPad đời cũ (Safari iOS 9), nơi youtube.com không còn chạy.

## Đưa lên GitHub Pages

1. Đăng nhập github.com → **New repository** → đặt tên, ví dụ `ipad-tube` → chọn **Public** → Create.
2. Bấm **Add file → Upload files**, kéo file `index.html` vào → **Commit changes**.
3. Vào **Settings → Pages** → mục *Branch* chọn `main` và `/ (root)` → **Save**.
4. Đợi 1–2 phút, link sẽ là: `https://<tên-github-của-bạn>.github.io/ipad-tube/`
5. Mở link trên iPad 3 bằng Safari → nút Chia sẻ → **Thêm vào Màn hình chính** để dùng như app.

## Cách dùng

- Gõ từ khoá → **Tìm / Xem** → chạm vào video.
- Hoặc dán link YouTube (youtube.com/watch?v=..., youtu.be/...) để xem thẳng.
- Mở thẳng một video: `https://.../ipad-tube/#VIDEO_ID`
- Không tìm/phát được: bấm **Thử máy chủ khác**.

## Cách hoạt động

Tìm kiếm và lấy video qua máy chủ Invidious (giao diện YouTube mã nguồn mở), phát file MP4 360p
mà iPad 3 giải mã được. Các máy chủ Invidious công cộng hay thay đổi / bị chặn — nếu tất cả trong
danh sách đều hỏng, lấy máy chủ mới tại https://api.invidious.io/ rồi dán vào ô "Máy chủ Invidious".
