"""Pretend ESP for testing without hardware: python3 sim_esp.py"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

states = [0, 0, 0, 0]

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)

    def api(self):
        if self.headers.get("X-Pin") != "2468":
            return self.reply(401, b"{}")
        url = urlparse(self.path)
        q = parse_qs(url.query)
        if url.path == "/api/toggle":
            i = int(q["ch"][0])
            states[i] ^= 1
        elif url.path == "/api/all":
            states[:] = [int(q["on"][0])] * 4
        self.reply(200, json.dumps({"states": states, "activeClients": 1}).encode())

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self.api()
        self.reply(200, (Path(__file__).parent / "web/dashboard.html").read_bytes(), "text/html; charset=utf-8")

    do_POST = api

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    print("Open http://127.0.0.1:8080  (PIN 2468)")
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
