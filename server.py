# -*- coding: utf-8 -*-
"""
Máy chủ YouTube nhỏ cho iPad đời cũ (iOS 9).
Chạy trên điện thoại / Android box bằng Termux, hoặc trên máy tính có Python 3.9+.

    python server.py            # mặc định cổng 8080
    python server.py 9000       # đổi cổng

Trên iPad mở: http://<địa-chỉ-IP-của-máy-này>:8080
"""
import json
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    import yt_dlp
except ImportError:
    print("Chưa cài yt-dlp. Chạy:  pip install -U \"yt-dlp[default]\"")
    sys.exit(1)

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
CHUNK = 64 * 1024

YDL_BASE = {"quiet": True, "no_warnings": True, "noplaylist": True}
# YouTube hiện cần một bộ chạy JavaScript để lấy link video; dùng Node.js nếu có.
YDL_BASE["js_runtimes"] = {"node": {}}

# Lưu tạm link video đã lấy (link YouTube hết hạn sau vài giờ)
_cache = {}
_cache_lock = threading.Lock()
CACHE_SECONDS = 3 * 3600


def ydl(**extra):
    opts = dict(YDL_BASE)
    opts.update(extra)
    try:
        return yt_dlp.YoutubeDL(opts)
    except TypeError:
        # bản yt-dlp cũ không biết js_runtimes
        opts.pop("js_runtimes", None)
        return yt_dlp.YoutubeDL(opts)


def search(q):
    with ydl(extract_flat=True) as y:
        info = y.extract_info("ytsearch20:" + q, download=False)
    out = []
    for e in info.get("entries") or []:
        vid = e.get("id")
        if not vid or len(vid) != 11:
            continue
        out.append({
            "id": vid,
            "title": e.get("title") or "",
            "author": e.get("channel") or e.get("uploader") or "",
            "duration": int(e.get("duration") or 0),
        })
    return out


def resolve(vid):
    """Trả về (url, headers) của bản MP4 có sẵn tiếng, H.264, <= 480p (iPad 3 phát được)."""
    now = time.time()
    with _cache_lock:
        hit = _cache.get(vid)
        if hit and now - hit[2] < CACHE_SECONDS:
            return hit[0], hit[1]
    fmt = ("18/best[ext=mp4][vcodec^=avc1][acodec!=none][height<=480]"
           "/best[ext=mp4][acodec!=none][vcodec!=none]")
    with ydl(format=fmt) as y:
        info = y.extract_info("https://www.youtube.com/watch?v=" + vid, download=False)
    url = info.get("url")
    headers = info.get("http_headers") or {}
    if not url and info.get("requested_formats"):
        raise RuntimeError("Video này không có bản MP4 liền tiếng phù hợp")
    with _cache_lock:
        _cache[vid] = (url, headers, now)
    return url, headers


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


PAGE = u"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>Tube nhà mình</title>
<style>
body{margin:0;font-family:-apple-system,Helvetica,Arial,sans-serif;background:#111;color:#eee}
header{background:#c00;padding:10px 14px;font-size:20px;font-weight:bold}
.wrap{padding:12px}
input[type=text]{width:70%;font-size:18px;padding:8px;border:0;border-radius:4px;-webkit-appearance:none}
button{font-size:17px;padding:8px 14px;border:0;border-radius:4px;background:#c00;color:#fff;-webkit-appearance:none}
#player{margin:12px 0}
#player video{width:100%;height:420px;background:#000}
#status{color:#fc6;margin:8px 0;min-height:20px}
.item{overflow:hidden;padding:8px 0;border-bottom:1px solid #333}
.item img{float:left;width:168px;height:94px;margin-right:10px;background:#222}
.item .t{font-size:16px;font-weight:bold}
.item .a{font-size:13px;color:#aaa;margin-top:4px}
</style></head><body>
<header>&#9654; Tube nhà mình</header>
<div class="wrap">
<div><input type="text" id="q" placeholder="Tìm video hoặc dán link YouTube">
<button id="go">Tìm / Xem</button></div>
<div id="status"></div><div id="player"></div><div id="results"></div>
</div>
<script>
(function(){
function $(i){return document.getElementById(i);}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function st(m){$('status').innerHTML=m||'';}
function fmt(s){var m=Math.floor(s/60),r=s%60;return m+':'+(r<10?'0':'')+r;}
function parseId(t){t=t.replace(/^\\s+|\\s+$/g,'');
 var m=t.match(/(?:v=|youtu\\.be\\/|\\/embed\\/|\\/shorts\\/|\\/live\\/)([A-Za-z0-9_-]{11})/);
 if(m)return m[1]; if(/^[A-Za-z0-9_-]{11}$/.test(t))return t; return null;}
function play(id){
 $('player').innerHTML='<video controls autoplay playsinline webkit-playsinline src="/stream?id='+id+'"></video>';
 var v=$('player').getElementsByTagName('video')[0];
 st('Đang chuẩn bị video, đợi vài giây...');
 v.addEventListener('playing',function(){st('');},false);
 v.addEventListener('error',function(){st('Không phát được video này. Thử video khác.');},false);
 window.scrollTo(0,0);}
function search(q){
 st('Đang tìm...');$('results').innerHTML='';
 var x=new XMLHttpRequest();x.open('GET','/search?q='+encodeURIComponent(q),true);
 x.onreadystatechange=function(){if(x.readyState!==4)return;
  if(x.status!==200){st('Tìm bị lỗi (mã '+x.status+'). Thử lại.');return;}
  var d=JSON.parse(x.responseText),h='';
  for(var i=0;i<d.length;i++){var v=d[i];
   h+='<div class="item" data-id="'+esc(v.id)+'"><img src="/thumb?id='+esc(v.id)+'">'+
    '<div class="t">'+esc(v.title)+'</div><div class="a">'+esc(v.author)+(v.duration?' · '+fmt(v.duration):'')+'</div></div>';}
  $('results').innerHTML=h;st(d.length?'':'Không có kết quả.');};
 x.send();}
function go(){var t=$('q').value;if(!t)return;$('q').blur();var id=parseId(t);if(id)play(id);else search(t);}
$('go').addEventListener('click',go,false);
$('q').addEventListener('keydown',function(e){if(e.keyCode===13)go();},false);
$('results').addEventListener('click',function(e){var el=e.target;
 while(el&&el!==this){if(el.getAttribute&&el.getAttribute('data-id')){play(el.getAttribute('data-id'));return;}el=el.parentNode;}},false);
})();
</script></body></html>
"""


def valid_id(v):
    return v and len(v) == 11 and all(c.isalnum() or c in "-_" for c in v)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stdout.write("%s %s\n" % (self.address_string(), fmt % args))

    def send_bytes(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                self.send_bytes(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
            elif u.path == "/search":
                q = (qs.get("q") or [""])[0].strip()
                data = search(q) if q else []
                self.send_bytes(200, json.dumps(data).encode("utf-8"), "application/json")
            elif u.path == "/thumb":
                vid = (qs.get("id") or [""])[0]
                if not valid_id(vid):
                    return self.send_bytes(400, b"bad id", "text/plain")
                self.proxy("https://i.ytimg.com/vi/%s/mqdefault.jpg" % vid, {})
            elif u.path == "/stream":
                vid = (qs.get("id") or [""])[0]
                if not valid_id(vid):
                    return self.send_bytes(400, b"bad id", "text/plain")
                url, headers = resolve(vid)
                self.proxy(url, headers, video=True)
            else:
                self.send_bytes(404, b"not found", "text/plain")
        except (BrokenPipeError, ConnectionResetError):
            pass  # iPad ngắt kết nối (tua, đóng video) - bình thường
        except Exception as e:  # noqa
            sys.stdout.write("Lỗi: %r\n" % (e,))
            try:
                self.send_bytes(500, ("Lỗi: %s" % e).encode("utf-8"), "text/plain; charset=utf-8")
            except Exception:
                pass

    def proxy(self, url, headers, video=False):
        """Chuyển tiếp dữ liệu, giữ nguyên yêu cầu Range để iPad tua được video."""
        h = dict(headers)
        rng = self.headers.get("Range")
        if rng:
            h["Range"] = rng
        req = urllib.request.Request(url, headers=h)
        try:
            up = urllib.request.urlopen(req, timeout=30)
        except urllib.error.HTTPError as e:
            if video and e.code in (403, 410):
                # link hết hạn: xoá cache để lần sau lấy lại
                with _cache_lock:
                    for k in list(_cache):
                        if _cache[k][0] == url:
                            del _cache[k]
            up = e
        code = up.getcode() if hasattr(up, "getcode") else up.code
        self.send_response(code)
        ctype = up.headers.get("Content-Type") or ("video/mp4" if video else "application/octet-stream")
        if video and not ctype.startswith("video/"):
            ctype = "video/mp4"
        self.send_header("Content-Type", ctype)
        for k in ("Content-Length", "Content-Range", "Accept-Ranges", "Last-Modified"):
            v = up.headers.get(k)
            if v:
                self.send_header(k, v)
        if video and not up.headers.get("Accept-Ranges"):
            self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        if self.command == "HEAD":
            up.close()
            return
        try:
            while True:
                b = up.read(CHUNK)
                if not b:
                    break
                self.wfile.write(b)
        finally:
            up.close()


def main():
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    srv.daemon_threads = True
    print("=" * 50)
    print(" Máy chủ đã chạy!")
    print(" Trên iPad mở Safari, gõ:  http://%s:%d" % (local_ip(), PORT))
    print(" Bấm Ctrl+C để tắt.")
    print("=" * 50)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("Đã tắt máy chủ.")


if __name__ == "__main__":
    main()
