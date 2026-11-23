#!/usr/bin/env python3
"""خادم محلي بسيط لاختبار المنصة على الكمبيوتر والهاتف.

    python3 serve.py            # المنفذ 8000
    python3 serve.py 9000       # منفذ مخصص
    python3 serve.py --no-open  # بدون فتح المتصفح

فتح index.html مباشرة يعمل أيضًا، لكن تسجيل عامل الخدمة وتثبيت التطبيق
يحتاجان HTTP، ولهذا يوفّر هذا الخادم الرابط المحلي ورابط الشبكة للهاتف.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import socket
import socketserver
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class Handler(http.server.SimpleHTTPRequestHandler):
    """خادم ملفات ثابتة مع منع التخزين المؤقت أثناء التطوير."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Service-Worker-Allowed", "/")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:  # noqa: D401 - سلوك الخادم
        if self.path.endswith((".png", ".woff2", ".webmanifest")):
            return
        super().log_message(fmt, *args)


def local_ip() -> str | None:
    try:
        # لا يُرسل أي بيانات فعلية؛ تُستخدم الواجهة لاستخراج عنوان الشبكة المحلية
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return None


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(description="خادم منصة النحو المحلي")
    parser.add_argument("port", nargs="?", type=int, default=8000, help="المنفذ (افتراضي 8000)")
    parser.add_argument("--no-open", action="store_true", help="لا تفتح المتصفح تلقائيًا")
    args = parser.parse_args()

    handler = functools.partial(Handler, directory=str(ROOT))
    with Server(("0.0.0.0", args.port), handler) as httpd:
        local_url = f"http://localhost:{args.port}/index.html"
        print("منصة النحو — خادم محلي")
        print(f"  الكمبيوتر: {local_url}")
        lan = local_ip()
        if lan:
            print(f"  الهاتف:    http://{lan}:{args.port}/index.html")
        print("  للإيقاف: Ctrl+C")
        if not args.no_open:
            webbrowser.open(local_url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nأُوقف الخادم.")


if __name__ == "__main__":
    main()
