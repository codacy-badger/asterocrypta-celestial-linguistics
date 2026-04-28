"""Safe signed policy-pack utilities.

Uses Ed25519 signatures, AES-GCM authenticated encryption, scrypt KDF,
trusted-key registry, TTL checks, and replay protection.
"""

from __future__ import annotations

from dataclasses import dataclass
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import time
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

ALLOWED_CAPABILITIES = {
    "can_generate_code",
    "can_read_telemetry",
    "can_write_audit_log",
    "can_schedule_tasks",
    "can_use_approved_integrations",
    "can_create_visible_codex",
    "can_ingest_evidence_mesh",
}

ALLOWED_POLICY_ACTIONS = {
    "LOG_AND_ALERT",
    "REQUIRE_HUMAN_APPROVAL",
    "PAUSE_AND_QUARANTINE",
    "REVOKE_SESSION",
    "INITIATE_RECOVERY_WORKFLOW",
    "SUSPEND_AGENT",
    "REQUEST_HUMAN_REVIEW",
    "RESTART_SUBSYSTEM",
}

class PolicyError(Exception):
    """Base policy error."""

class TrustError(PolicyError):
    """Signer is not in the trusted registry."""

class ReplayError(PolicyError):
    """Pack was already processed."""

class ExpiredPackError(PolicyError):
    """Pack is outside the allowed time window."""

class IntegrityError(PolicyError):
    """Hash, signature, or decrypt validation failed."""


def canonical_json(data: dict[str, Any]) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def b64e(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def b64d(data: str) -> bytes:
    return base64.b64decode(data.encode("ascii"))


def derive_key(passphrase: str, salt: bytes, n: int = 2**15) -> bytes:
    kdf = Scrypt(salt=salt, length=32, n=n, r=8, p=1)
    return kdf.derive(passphrase.encode("utf-8"))


def validate_policy_spec(spec: dict[str, Any]) -> None:
    caps = spec.get("capabilities", {})
    if not isinstance(caps, dict):
        raise PolicyError("capabilities must be an object")
    unknown_caps = sorted(set(caps) - ALLOWED_CAPABILITIES)
    if unknown_caps:
        raise PolicyError(f"unknown capabilities: {unknown_caps}")

    policy_logic = spec.get("policy_logic", {})
    if not isinstance(policy_logic, dict):
        raise PolicyError("policy_logic must be an object")
    for trigger, action in policy_logic.items():
        if action not in ALLOWED_POLICY_ACTIONS:
            raise PolicyError(f"unsupported action for {trigger}: {action}")


@dataclass
class EncryptedPack:
    manifest: dict[str, Any]
    ciphertext_b64: str
    nonce_b64: str
    salt_b64: str
    signature_b64: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "manifest": self.manifest,
            "ciphertext_b64": self.ciphertext_b64,
            "nonce_b64": self.nonce_b64,
            "salt_b64": self.salt_b64,
            "signature_b64": self.signature_b64,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EncryptedPack":
        return cls(
            manifest=data["manifest"],
            ciphertext_b64=data["ciphertext_b64"],
            nonce_b64=data["nonce_b64"],
            salt_b64=data["salt_b64"],
            signature_b64=data["signature_b64"],
        )


class AgentSpecCrypto:
    def __init__(self, private_key_path: str | Path, key_passphrase: str | None = None) -> None:
        self.private_key_path = Path(private_key_path)
        self.key_passphrase = key_passphrase
        self.private_key_path.parent.mkdir(parents=True, exist_ok=True)
        self.private_key = self._load_or_generate_key()
        self.public_key = self.private_key.public_key()

    def _load_or_generate_key(self) -> ed25519.Ed25519PrivateKey:
        password = self.key_passphrase.encode("utf-8") if self.key_passphrase else None
        if self.private_key_path.exists():
            return serialization.load_pem_private_key(self.private_key_path.read_bytes(), password=password)

        private_key = ed25519.Ed25519PrivateKey.generate()
        encryption = serialization.BestAvailableEncryption(password) if password else serialization.NoEncryption()
        self.private_key_path.write_bytes(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=encryption,
            )
        )
        return private_key

    def public_key_b64(self) -> str:
        raw = self.public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        return b64e(raw)

    def encrypt_spec(self, spec: dict[str, Any], passphrase: str, ttl_seconds: int = 3600, kdf_n: int = 2**15) -> EncryptedPack:
        validate_policy_spec(spec)
        plaintext = canonical_json(spec)
        salt = os.urandom(16)
        nonce = os.urandom(12)
        key = derive_key(passphrase, salt, n=kdf_n)
        ciphertext = AESGCM(key).encrypt(nonce, plaintext, None)
        now = int(time.time())
        manifest = {
            "schema_version": "3.0.0-safe",
            "creator": spec.get("creator", "unknown"),
            "content_type": "agent_policy_spec",
            "public_key_b64": self.public_key_b64(),
            "spec_hash_sha256": hashlib.sha256(plaintext).hexdigest(),
            "ciphertext_hash_sha256": hashlib.sha256(ciphertext).hexdigest(),
            "timestamp": now,
            "expires_at": now + ttl_seconds,
            "kdf": {"name": "scrypt", "n": kdf_n, "r": 8, "p": 1},
        }
        signature = self.private_key.sign(canonical_json(manifest) + ciphertext)
        return EncryptedPack(manifest, b64e(ciphertext), b64e(nonce), b64e(salt), b64e(signature))


class TrustedKeyRegistry:
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else None
        self.keys: set[str] = set()
        if self.path and self.path.exists():
            self.keys = set(json.loads(self.path.read_text()).get("trusted_public_keys_b64", []))

    def trust(self, public_key_b64: str) -> None:
        self.keys.add(public_key_b64)
        self.save()

    def is_trusted(self, public_key_b64: str) -> bool:
        return not self.keys or public_key_b64 in self.keys

    def save(self) -> None:
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps({"trusted_public_keys_b64": sorted(self.keys)}, indent=2))


class ReplayCache:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.seen: set[str] = set()
        if self.path.exists():
            self.seen = set(json.loads(self.path.read_text()).get("seen_pack_ids", []))

    def check_and_add(self, pack_id: str) -> None:
        if pack_id in self.seen:
            raise ReplayError(f"pack already processed: {pack_id}")
        self.seen.add(pack_id)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"seen_pack_ids": sorted(self.seen)}, indent=2))


class AgentPackVerifier:
    def __init__(self, passphrase: str, trusted_keys: TrustedKeyRegistry, replay_cache: ReplayCache, max_age_seconds: int = 7200) -> None:
        self.passphrase = passphrase
        self.trusted_keys = trusted_keys
        self.replay_cache = replay_cache
        self.max_age_seconds = max_age_seconds

    def verify_and_decrypt(self, pack: EncryptedPack) -> dict[str, Any]:
        manifest = pack.manifest
        now = int(time.time())
        timestamp = int(manifest["timestamp"])
        expires_at = int(manifest["expires_at"])
        if timestamp > now + 60 or now > expires_at or now - timestamp > self.max_age_seconds:
            raise ExpiredPackError("pack is outside allowed time window")

        public_key_b64 = manifest["public_key_b64"]
        if not self.trusted_keys.is_trusted(public_key_b64):
            raise TrustError("pack public key is not trusted")

        ciphertext = b64d(pack.ciphertext_b64)
        ciphertext_hash = hashlib.sha256(ciphertext).hexdigest()
        if not hmac.compare_digest(ciphertext_hash, manifest["ciphertext_hash_sha256"]):
            raise IntegrityError("ciphertext hash mismatch")

        self.replay_cache.check_and_add(ciphertext_hash)

        public_key = ed25519.Ed25519PublicKey.from_public_bytes(b64d(public_key_b64))
        try:
            public_key.verify(b64d(pack.signature_b64), canonical_json(manifest) + ciphertext)
        except InvalidSignature as exc:
            raise IntegrityError("invalid signature") from exc

        kdf = manifest.get("kdf", {})
        key = derive_key(self.passphrase, b64d(pack.salt_b64), n=int(kdf.get("n", 2**15)))
        plaintext = AESGCM(key).decrypt(b64d(pack.nonce_b64), ciphertext, None)
        if not hmac.compare_digest(hashlib.sha256(plaintext).hexdigest(), manifest["spec_hash_sha256"]):
            raise IntegrityError("plaintext hash mismatch")
        spec = json.loads(plaintext.decode("utf-8"))
        validate_policy_spec(spec)
        return spec
