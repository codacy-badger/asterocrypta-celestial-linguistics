"""Tests for approval_workflow_api.py."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

import approval_workflow_api


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_handler(
    path: str,
    *,
    body: bytes = b"",
) -> approval_workflow_api.Handler:
    """Create a Handler with mocked transport; only _send is exercised."""
    handler = approval_workflow_api.Handler.__new__(approval_workflow_api.Handler)
    handler.path = path
    handler.headers = {"content-length": str(len(body))}
    handler.rfile = __import__("io").BytesIO(body)
    handler.server = MagicMock()
    handler.request = MagicMock()
    handler.client_address = ("127.0.0.1", 0)
    return handler


def _capture_send(handler: approval_workflow_api.Handler) -> list[tuple[int, object]]:
    """Monkey-patch _send so we can inspect the status/payload sent."""
    sent: list[tuple[int, object]] = []
    handler._send = lambda status, payload: sent.append((status, payload))  # type: ignore[method-assign]
    return sent


# ---------------------------------------------------------------------------
# append_approval
# ---------------------------------------------------------------------------


class TestAppendApproval:
    def test_first_record_has_empty_previous_hash(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        record = approval_workflow_api.append_approval(
            {"approver_id": "alice", "reason": "ok", "pack_id": "p1", "expires_at": 9999}
        )
        assert record["previous_hash"] == ""

    def test_second_record_chains_previous_hash(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        r1 = approval_workflow_api.append_approval(
            {"approver_id": "alice", "reason": "first", "pack_id": "p1", "expires_at": 9999}
        )
        r2 = approval_workflow_api.append_approval(
            {"approver_id": "bob", "reason": "second", "pack_id": "p2", "expires_at": 9999}
        )
        assert r2["previous_hash"] == r1["event_hash"]

    def test_event_hash_is_sha256_of_canonical_json(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        record = approval_workflow_api.append_approval(
            {"approver_id": "alice", "reason": "r", "pack_id": "p1", "expires_at": 9}
        )
        # Re-derive expected hash (event_hash was added after hashing, so strip it)
        without_hash = {k: v for k, v in record.items() if k != "event_hash"}
        canonical = json.dumps(without_hash, sort_keys=True, separators=(",", ":"))
        expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        assert record["event_hash"] == expected

    def test_record_type_is_human_approval(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        record = approval_workflow_api.append_approval(
            {"approver_id": "x", "reason": "r", "pack_id": "p", "expires_at": 0}
        )
        assert record["type"] == "human_approval"

    def test_record_persisted_to_jsonl(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        store = tmp_path / "approvals.jsonl"
        monkeypatch.setattr(approval_workflow_api, "STORE", store)
        approval_workflow_api.append_approval(
            {"approver_id": "a", "reason": "r", "pack_id": "p", "expires_at": 1}
        )
        lines = [l for l in store.read_text().splitlines() if l.strip()]
        assert len(lines) == 1
        assert json.loads(lines[0])["type"] == "human_approval"

    def test_three_records_form_chain(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        records = [
            approval_workflow_api.append_approval(
                {"approver_id": "u", "reason": "r", "pack_id": f"p{i}", "expires_at": 0}
            )
            for i in range(3)
        ]
        assert records[1]["previous_hash"] == records[0]["event_hash"]
        assert records[2]["previous_hash"] == records[1]["event_hash"]


# ---------------------------------------------------------------------------
# Handler — GET /approvals
# ---------------------------------------------------------------------------


class TestHandlerGet:
    def test_get_approvals_returns_empty_list_when_no_store(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "no_file.jsonl"
        )
        handler = _make_handler("/approvals")
        sent = _capture_send(handler)
        handler.do_GET()
        assert sent == [(200, [])]

    def test_get_approvals_returns_stored_records(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        store = tmp_path / "approvals.jsonl"
        monkeypatch.setattr(approval_workflow_api, "STORE", store)
        approval_workflow_api.append_approval(
            {"approver_id": "a", "reason": "r", "pack_id": "p", "expires_at": 0}
        )
        handler = _make_handler("/approvals")
        sent = _capture_send(handler)
        handler.do_GET()
        status, payload = sent[0]
        assert status == 200
        assert isinstance(payload, list) and len(payload) == 1

    def test_get_unknown_path_returns_404(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "no_file.jsonl"
        )
        handler = _make_handler("/unknown")
        sent = _capture_send(handler)
        handler.do_GET()
        assert sent[0][0] == 404


# ---------------------------------------------------------------------------
# Handler — POST /approvals
# ---------------------------------------------------------------------------


class TestHandlerPost:
    def _post(
        self,
        path: str,
        body: dict | bytes,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> tuple[int, object]:
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        handler = _make_handler(path, body=raw)
        sent = _capture_send(handler)
        handler.do_POST()
        return sent[0]

    def test_valid_post_returns_201(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        status, payload = self._post(
            "/approvals",
            {"approver_id": "alice", "reason": "ok", "pack_id": "abc", "expires_at": 9999},
            tmp_path,
            monkeypatch,
        )
        assert status == 201
        assert payload["type"] == "human_approval"

    def test_missing_fields_returns_400(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        status, payload = self._post(
            "/approvals",
            {"approver_id": "alice"},  # missing reason, pack_id, expires_at
            tmp_path,
            monkeypatch,
        )
        assert status == 400
        assert payload["error"] == "missing_fields"
        assert "reason" in payload["fields"]

    def test_invalid_json_returns_400(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        status, payload = self._post(
            "/approvals",
            b"not-valid-json{{{",
            tmp_path,
            monkeypatch,
        )
        assert status == 400
        assert payload["error"] == "invalid_json"

    def test_post_unknown_path_returns_404(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        status, payload = self._post(
            "/other",
            {"approver_id": "x", "reason": "r", "pack_id": "p", "expires_at": 0},
            tmp_path,
            monkeypatch,
        )
        assert status == 404

    def test_post_empty_body_treated_as_empty_object(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # Empty body is treated as {} — all required fields are missing
        monkeypatch.setattr(
            approval_workflow_api, "STORE", tmp_path / "approvals.jsonl"
        )
        handler = _make_handler("/approvals", body=b"")
        sent = _capture_send(handler)
        handler.do_POST()
        status, payload = sent[0]
        assert status == 400
        assert payload["error"] == "missing_fields"

    def test_all_required_fields_listed_when_all_missing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        status, payload = self._post("/approvals", {}, tmp_path, monkeypatch)
        assert status == 400
        assert set(payload["fields"]) == {"approver_id", "reason", "pack_id", "expires_at"}
