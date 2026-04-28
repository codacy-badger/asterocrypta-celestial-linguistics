"""End-to-end Asterocrypta demo.

Creates a safe policy spec, renders its visible conlang layer, encrypts/signs it,
verifies/decrypts it, and ingests a provenance record into the Evidence Mesh.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from asterocrypta_noctis import AsterocryptaRenderer
from evidence_mesh import EvidenceMesh
from phaseform.crypto import AgentPackVerifier, AgentSpecCrypto, ReplayCache, TrustedKeyRegistry


SAMPLE_SPEC = {
    "creator": "GoodshytGroup",
    "identity": {
        "role": "safe_symbolic_policy_builder",
        "clearance": "RESEARCH_LOCAL",
        "project": "Asterocrypta_Celestial_Linguistics",
    },
    "capabilities": {
        "can_generate_code": True,
        "can_read_telemetry": True,
        "can_write_audit_log": True,
        "can_schedule_tasks": False,
        "can_use_approved_integrations": False,
        "can_create_visible_codex": True,
        "can_ingest_evidence_mesh": True,
    },
    "policy_logic": {
        "on_unauthorized_access": "LOG_AND_ALERT",
        "on_integrity_failure": "SUSPEND_AGENT",
        "on_sensitive_action": "REQUIRE_HUMAN_APPROVAL",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--passphrase", required=True)
    parser.add_argument("--workdir", default=".asterocrypta_demo")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    if args.reset:
        for name in ["seen_packs.json", "evidence.db", "trusted_keys.json", "creator_ed25519.pem"]:
            target = workdir / name
            if target.exists():
                target.unlink()

    renderer = AsterocryptaRenderer(seed="demo")
    print(renderer.codex_page("silence opens the recurrence gate", epoch="E1"))

    crypto = AgentSpecCrypto(workdir / "creator_ed25519.pem")
    pack = crypto.encrypt_spec(SAMPLE_SPEC, args.passphrase)
    pack_path = workdir / "sample_policy.enc"
    pack_path.write_text(json.dumps(pack.to_dict(), indent=2), encoding="utf-8")

    trusted = TrustedKeyRegistry(workdir / "trusted_keys.json")
    trusted.trust(crypto.public_key_b64())
    verifier = AgentPackVerifier(args.passphrase, trusted, ReplayCache(workdir / "seen_packs.json"))
    decoded = verifier.verify_and_decrypt(pack)

    mesh = EvidenceMesh(workdir / "evidence.db")
    record = mesh.ingest_verified_pack(decoded, pack.manifest)

    print(json.dumps({
        "encrypted_pack": str(pack_path),
        "decoded_project": decoded["identity"]["project"],
        "evidence_record": record.record_id,
        "integrity": "PASS",
    }, indent=2))


if __name__ == "__main__":
    main()
