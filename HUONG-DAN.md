# Biến điện thoại Android cũ thành máy chủ YouTube cho iPad 3

```
iPad 3 (Safari cũ)  ──Wi-Fi──►  Điện thoại Android  ──Internet──►  YouTube
```

## Cần có
- Điện thoại Android **7 trở lên** (Cài đặt → Giới thiệu điện thoại → Phiên bản Android).
- Còn trống khoảng **500 MB**.
- Điện thoại và iPad **cùng một Wi-Fi**. Cắm sạc điện thoại để nó chạy lâu.

## Bước 1: Cài Termux
1. Trên điện thoại, mở trình duyệt, vào **f-droid.org/packages/com.termux**
2. Bấm **Download APK**, mở file vừa tải, cho phép cài app từ nguồn này, bấm **Cài đặt**.
   (Không dùng bản Termux trên Google Play: bản đó đã cũ và lỗi.)

## Bước 2: Cài Python, Node.js và yt-dlp
Mở **Termux**, gõ lần lượt từng dòng, mỗi dòng xong bấm Enter và đợi chạy hết
(nếu hỏi `[Y/n]` thì gõ `y` rồi Enter):

```
pkg update -y && pkg upgrade -y
pkg install -y python nodejs
pip install -U "yt-dlp[default]"
```

## Bước 3: Lấy chương trình máy chủ
```
curl -L -o server.py https://raw.githubusercontent.com/huy12vn2007-spec/ipad-tube/main/server.py
```

## Bước 4: Chạy máy chủ
```
termux-wake-lock
python server.py
```
Màn hình sẽ hiện dòng kiểu:
```
 Trên iPad mở Safari, gõ:  http://192.168.1.23:8080
```
Ghi lại địa chỉ đó. **Để nguyên Termux chạy**, có thể tắt màn hình điện thoại
(`termux-wake-lock` giữ cho máy không ngủ làm tắt máy chủ).

## Bước 5: Xem trên iPad
Mở Safari, gõ đúng địa chỉ ở bước 4 (bắt đầu bằng `http://`, **không phải** https).
Gõ tìm video → chạm vào video → đợi vài giây là phát.
Mẹo: Chia sẻ → **Thêm vào Màn hình chính** để lần sau chạm một cái là mở.

## Lần sau mở lại
Mở Termux, gõ:
```
termux-wake-lock
python server.py
```

## Khi gặp lỗi
| Lỗi | Cách xử lý |
|---|---|
| iPad không mở được địa chỉ | Kiểm tra iPad và điện thoại cùng Wi-Fi; Termux còn đang chạy |
| Tìm được nhưng video không phát | Cập nhật yt-dlp: `pip install -U "yt-dlp[default]"` rồi chạy lại |
| Một video riêng lẻ không phát | Video đó không có bản MP4 phù hợp, thử video khác |
| Địa chỉ IP thay đổi sau khi bật lại Wi-Fi | Xem lại dòng địa chỉ mới trong Termux |

Mỗi tháng nên chạy lệnh cập nhật yt-dlp một lần, vì YouTube hay thay đổi.
