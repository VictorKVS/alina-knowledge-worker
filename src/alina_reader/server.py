"""Loopback HTTP UI for the local TXT pilot (DR-01/DR-13).

A fresh random session token is required on every data request. No CORS, path
imports, cookies, external API or knowledge publication. Local OS user trust only.
"""
from __future__ import annotations

import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
from urllib.parse import urlsplit, parse_qs

from .core import ReaderError
from .service import ReaderService

RUN_PATH = re.compile(r"/api/reader/jobs/(RUN-[a-f0-9]{32})(?:/(preview|export))?\Z")
UI = Path(__file__).with_name("ui.html").read_bytes()


class ReaderHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port: int, service: ReaderService):
        super().__init__(("127.0.0.1", port), Handler)
        self.service = service
        self.token = secrets.token_urlsafe(32)
        self.origin = f"http://127.0.0.1:{self.server_port}"
        self.host_header = f"127.0.0.1:{self.server_port}"


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    server_version = "ALINA-Reader/0.1"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(20)

    def log_message(self, fmt, *args):
        # No URL, tokens, file names or document text in logs.
        pass

    def _send(self, status, content, content_type="application/json; charset=utf-8", download=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        if download:
            self.send_header("Content-Disposition", 'attachment; filename="ALINA_REPRESENTATION.json"')
        self.end_headers()
        try:
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass

    def _json(self, status, obj):
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _error(self, status, code):
        self._json(status, {"error": code})

    def _host_ok(self):
        return self.headers.get_all("Host") == [self.server.host_header]

    def _authorized(self, *, post=False):
        if not self._host_ok():
            self._error(403, "HOST_DENIED")
            return False
        origins = self.headers.get_all("Origin") or []
        if (post and origins != [self.server.origin]) or (origins and origins != [self.server.origin]):
            self._error(403, "ORIGIN_DENIED")
            return False
        token = self.headers.get_all("X-Alina-Reader-Token") or []
        if len(token) != 1 or not hmac.compare_digest(token[0].encode("utf-8"), self.server.token.encode("ascii")):
            self._error(403, "AUTH_DENIED")
            return False
        return True

    def do_GET(self):
        path = urlsplit(self.path)
        if path.path == "/" and not path.query:
            if not self._host_ok():
                self._error(403, "HOST_DENIED")
                return
            self._send(200, UI, "text/html; charset=utf-8")
            return
        if not self._authorized():
            return
        match = RUN_PATH.fullmatch(path.path)
        if not match:
            self._error(404, "NOT_FOUND")
            return
        run_id, operation = match.groups()
        meta = self.server.service.metadata(run_id)
        if meta is None:
            self._error(404, "NOT_FOUND")
            return
        try:
            if operation == "preview":
                params = parse_qs(path.query)
                start = int(params.get("start", ["0"])[0])
                self._json(200, self.server.service.preview(run_id, start))
            elif operation == "export":
                self._send(200, self.server.service.representation_bytes(run_id), download=True)
            else:
                self._json(200, meta)
        except ReaderError as exc:
            self._error(404 if exc.code == "NOT_FOUND" else 409, exc.code)
        except (ValueError, OSError):
            self._error(400, "REQUEST_OR_STORE_ERROR")

    def do_POST(self):
        if not self._authorized(post=True):
            return
        if self.path != "/api/reader/jobs":
            self._error(404, "NOT_FOUND")
            return
        if self.headers.get_all("Transfer-Encoding"):
            self._error(400, "TRANSFER_ENCODING_DENIED")
            return
        lengths = self.headers.get_all("Content-Length") or []
        if len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,12}", lengths[0]):
            self._error(400, "INVALID_LENGTH")
            return
        size = int(lengths[0])
        if size > self.server.service.max_bytes:
            self._error(413, "LIMIT_EXCEEDED")
            return
        if self.headers.get("Content-Type") != "application/octet-stream":
            self._error(415, "UNSUPPORTED_CONTENT_TYPE")
            return
        extensions = self.headers.get_all("X-File-Extension") or []
        hints = self.headers.get_all("X-Encoding-Hint") or ["auto"]
        if len(extensions) != 1 or len(hints) != 1:
            self._error(400, "INVALID_REQUEST")
            return
        try:
            meta = self.server.service.read(self.rfile, size, extensions[0], hints[0])
        except ReaderError as exc:
            self._error(409 if exc.code == "READER_BUSY" else 400, exc.code)
            return
        except (OSError, ValueError):
            self._error(500, "STORE_OR_RUNTIME_ERROR")
            return
        # HTTP 200 means transport complete, not document READY.
        self._json(200, meta)
