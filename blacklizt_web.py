#!/usr/bin/env python3
"""Servidor local do BlackLizt. Expõe apenas a interface e o proxy do Ollama."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

HOST = "127.0.0.1"
PORT = int(os.environ.get("BLACKLIZT_PORT", "8000"))
OLLAMA = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")

class Handler(BaseHTTPRequestHandler):
    server_version = "BlackLiztLocal/1.0"

    def log_message(self, fmt, *args):
        print("[BlackLizt]", fmt % args)

    def send_bytes(self, status, content, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            try:
                with open(os.path.join(os.path.dirname(__file__), "index.html"), "rb") as f:
                    self.send_bytes(200, f.read(), "text/html; charset=utf-8")
            except OSError:
                self.send_bytes(404, b"index.html nao encontrado", "text/plain; charset=utf-8")
            return
        if self.path == "/api/tags":
            self.proxy("GET", "/api/tags", None)
            return
        self.send_bytes(404, b"Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_bytes(404, b"Not found", "text/plain; charset=utf-8")
            return
        length = int(self.headers.get("Content-Length", "0"))
        if length < 2 or length > 2_000_000:
            self.send_bytes(413, b'{"error":"Payload invalido"}', "application/json")
            return
        try:
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict) or not isinstance(payload.get("messages"), list):
                raise ValueError("Formato de conversa inválido")
            body = json.dumps(payload).encode("utf-8")
        except (ValueError, UnicodeDecodeError):
            self.send_bytes(400, b'{"error":"JSON invalido"}', "application/json")
            return
        self.proxy("POST", "/api/chat", body)

    def proxy(self, method, path, body):
        req = Request(OLLAMA + path, data=body, method=method,
                      headers={"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=600) as response:
                self.send_bytes(response.status, response.read(12_000_000),
                                response.headers.get("Content-Type", "application/json"))
        except HTTPError as e:
            self.send_bytes(e.code, e.read(1_000_000), "application/json")
        except (URLError, TimeoutError, OSError) as e:
            msg = json.dumps({"error": "Ollama indisponível: " + str(e)}).encode()
            self.send_bytes(503, msg, "application/json")

if __name__ == "__main__":
    print(f"BlackLizt em http://{HOST}:{PORT}")
    print(f"Proxy Ollama: {OLLAMA}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
