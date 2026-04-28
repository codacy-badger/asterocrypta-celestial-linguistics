"""Minimal SQLite provenance store for verified policy packs."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
import time
from typing import Any


@dataclass
class EvidenceRecord:
    record_id: str
    created_at: int
    channel: str
    label: str
    source_reliability: float
    confidence_low: float
    confidence_high: float
    manifest_hash: str
    claim: str
    provenance_json: str


class EvidenceMesh:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self._init()

    def _init(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS evidence_records (
                record_id TEXT PRIMARY KEY,
                created_at INTEGER NOT NULL,
                channel TEXT NOT NULL,
                label TEXT NOT NULL,
                source_reliability REAL NOT NULL,
                confidence_low REAL NOT NULL,
                confidence_high REAL NOT NULL,
                manifest_hash TEXT NOT NULL,
                claim TEXT NOT NULL,
                provenance_json TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    @staticmethod
    def label_for_spec(spec: dict[str, Any]) -> str:
        caps = spec.get("capabilities", {})
        if caps.get("can_use_approved_integrations") and caps.get("can_schedule_tasks"):
            return "CONTROLLED"
        return "UNCLASSIFIED"

    @staticmethod
    def reliability_from_manifest(manifest: dict[str, Any]) -> float:
        age_seconds = max(0, int(time.time()) - int(manifest["timestamp"]))
        age_days = age_seconds / 86400
        return max(0.70, round(0.95 - (0.01 * age_days), 4))

    def ingest_verified_pack(self, spec: dict[str, Any], manifest: dict[str, Any]) -> EvidenceRecord:
        manifest_json = json.dumps(manifest, sort_keys=True)
        manifest_hash = hashlib.sha256(manifest_json.encode("utf-8")).hexdigest()
        claim = f"Verified policy pack for {spec.get('identity', {}).get('project', 'unknown project')}"
        record_id = hashlib.sha256((manifest_hash + claim).encode("utf-8")).hexdigest()
        provenance = {
            "source": "asterocrypta_policy_pack",
            "creator": manifest.get("creator"),
            "schema_version": manifest.get("schema_version"),
            "content_type": manifest.get("content_type"),
            "spec_hash_sha256": manifest.get("spec_hash_sha256"),
            "ciphertext_hash_sha256": manifest.get("ciphertext_hash_sha256"),
        }
        record = EvidenceRecord(
            record_id=record_id,
            created_at=int(time.time()),
            channel="ARCHIVE",
            label=self.label_for_spec(spec),
            source_reliability=self.reliability_from_manifest(manifest),
            confidence_low=0.91,
            confidence_high=0.97,
            manifest_hash=manifest_hash,
            claim=claim,
            provenance_json=json.dumps(provenance, sort_keys=True),
        )
        self.conn.execute(
            """
            INSERT OR REPLACE INTO evidence_records
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.record_id,
                record.created_at,
                record.channel,
                record.label,
                record.source_reliability,
                record.confidence_low,
                record.confidence_high,
                record.manifest_hash,
                record.claim,
                record.provenance_json,
            ),
        )
        self.conn.commit()
        return record

    def query(self, text: str = "") -> list[dict[str, Any]]:
        cur = self.conn.execute(
            """
            SELECT record_id, created_at, channel, label, source_reliability,
                   confidence_low, confidence_high, manifest_hash, claim, provenance_json
            FROM evidence_records
            WHERE claim LIKE ?
            ORDER BY created_at DESC
            """,
            (f"%{text}%",),
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]
