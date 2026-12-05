"""A small local HTTP API, for the Discourse constructs and other CCN apps.

GET  /health          -> {"ok": true}
GET  /voices          -> {"voices": [{"name", "title", "lang"}]}
POST /speak           {"voice": "hoshino", "text": "..."} -> audio/wav

Listens on 127.0.0.1 by default. If CCN_KOE_TOKEN is set, every request but
/health must carry "Authorization: Bearer <token>". Nothing is stored: no text,
no audio, no logs of what is said.
"""
from __future__ import annotations

import hmac
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .engine import MAX_CHARS, Engine
from .voices import load_all

MAX_BODY = 16 * 1024


def make_handler(engine: Engine, voices: dict, token: str | None):
    lock = threading.Lock()  # one synthesis at a time keeps memory flat

    class Handler(BaseHTTPRequestHandler):
        server_version = "ccn-koe"

        def log_message(self, *args):  # never log request content
            pass

        def _json(self, code: int, obj) -> None:
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _authorised(self) -> bool:
            if not token:
                return True
            got = self.headers.get("Authorization", "")
            return hmac.compare_digest(got.encode(), f"Bearer {token}".encode())

        def do_GET(self):
            if self.path == "/health":
                return self._json(200, {"ok": True})
            if not self._authorised():
                return self._json(401, {"error": "unauthorised"})
            if self.path == "/voices":
                return self._json(200, {"voices": [
                    {"name": v.name, "title": v.title, "lang": v.lang} for v in voices.values()]})
            self._json(404, {"error": "not found"})

        def do_POST(self):
            if not self._authorised():
                return self._json(401, {"error": "unauthorised"})
            if self.path != "/speak":
                return self._json(404, {"error": "not found"})
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > MAX_BODY:
                return self._json(413, {"error": "body missing or too large"})
            try:
                req = json.loads(self.rfile.read(n))
                voice = voices[req.get("voice", "hoshino")]
                text = str(req["text"])
            except KeyError as e:
                return self._json(400, {"error": f"unknown or missing {e}"})
            except (ValueError, TypeError):
                return self._json(400, {"error": "bad JSON"})
            if len(text) > MAX_CHARS:
                return self._json(413, {"error": f"text over {MAX_CHARS} characters"})
            try:
                with lock:
                    wav = engine.wav_bytes(text, voice)
            except ValueError as e:
                return self._json(400, {"error": str(e)})
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(wav)))
            self.end_headers()
            self.wfile.write(wav)

    return Handler


def serve(host: str = "127.0.0.1", port: int = 8790) -> None:
    engine, voices = Engine(), load_all()
    token = os.environ.get("CCN_KOE_TOKEN") or None
    if host not in ("127.0.0.1", "localhost", "::1") and not token:
        raise SystemExit("refusing to listen beyond this machine without CCN_KOE_TOKEN")
    httpd = ThreadingHTTPServer((host, port), make_handler(engine, voices, token))
    print(f"ccn-koe listening on http://{host}:{port} ({len(voices)} voices)")
    httpd.serve_forever()
