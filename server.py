"""LedgerLens ID demo server — stdlib only. python3 server.py [port]

Serves app/index.html and POST /api/ask {question, text} -> cited answer.
Without NEBIUS_API_KEY+NEBIUS_MODEL it runs the labeled mock pipeline;
with them it calls Nebius Token Factory directly. Key stays server-side.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from ledgerlens import reconcile
from tokenfactory import ask, live

ROOT = Path(__file__).parent
MAX_BODY = 64_000


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, (ROOT / "app" / "index.html").read_bytes(),
                       "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._send(200, json.dumps(
                {"ok": True, "mode": "token-factory-live" if live()
                 else "mock-no-api-key"}))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY:
            return self._send(413, json.dumps({"error": "too large"}))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._send(400, json.dumps({"error": "bad json"}))
        try:
            if self.path == "/api/ask":
                result = ask(str(payload.get("question", ""))[:500],
                             str(payload.get("text", ""))[:20000])
            elif self.path == "/api/reconcile":
                result = reconcile(str(payload.get("doc", ""))[:20000],
                                   str(payload.get("bank", ""))[:20000])
            else:
                return self._send(404, json.dumps({"error": "not found"}))
        except Exception as exc:  # live API errors surface honestly, no fake answer
            return self._send(502, json.dumps(
                {"error": f"model call failed: {type(exc).__name__}"}))
        self._send(200, json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"LedgerLens demo http://127.0.0.1:{port} "
          f"({'Token Factory live' if live() else 'MOCK mode, no API key'})")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
