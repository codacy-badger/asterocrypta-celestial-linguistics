"""
Minimal approval workflow API.

Run:
    python approval_workflow_api.py

Endpoints:
    POST /approvals
    GET  /approvals
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import hashlib
import json
import time
from pathlib import Path
from typing import Any

STORE = Path(".asterocrypta_approvals.jsonl")


def append_approval(record: dict[str, Any]) -> dict[str, Any]:
    previous_hash = ""
    if STORE.exists():
        lines = [line for line in STORE.read_text().splitlines() if line.strip()]
        if lines:
            previous_hash = json.loads(lines[-1])["event_hash"]

    record = {
        "type": "human_approval",
        "created_at": int(time.time()),
        "previous_hash": previous_hash,
        **record,
    }
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
    record["event_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
    return record


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, payload: Any) -> None:
        data = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path != "/approvals":
            self._send(404, {"error": "not_found"})
            return
        rows = []
        if STORE.exists():
            rows = [json.loads(line) for line in STORE.read_text().splitlines() if line.strip()]
        self._send(200, rows)

    def do_POST(self) -> None:
        if self.path != "/approvals":
            self._send(404, {"error": "not_found"})
            return
        length = int(self.headers.get("content-length", "0"))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self._send(400, {"error": "invalid_json", "message": "Request body must be valid JSON."})
            return

        required = {"approver_id", "reason", "pack_id", "expires_at"}
        missing = sorted(required - set(body))
        if missing:
            self._send(400, {"error": "missing_fields", "fields": missing})
            return

        record = append_approval(body)
        self._send(201, record)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8787), Handler).serve_forever()
