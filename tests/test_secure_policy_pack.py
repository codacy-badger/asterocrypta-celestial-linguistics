"""Tests for secure_policy_pack.py."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import pytest

import secure_policy_pack as spp

# Use the minimum valid scrypt cost parameter (n must be a power of 2 >= 2)
# to keep tests fast without weakening production settings.
_KDF_N = 2


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def valid_spec() -> dict[str, Any]:
    return {
        "creator": "test",
        "capabilities": {"can_read_logs": True, "can_write_reports": False},
        "policy_logic": {
            "anomaly_detected": "LOG_AND_ALERT",
            "critical_failure": "REQUEST_HUMAN_REVIEW",
        },
    }


@pytest.fixture
def tmp_crypto(tmp_path: Path) -> spp.AgentSpecCrypto:
    return spp.AgentSpecCrypto(str(tmp_path / "signing_key.pem"))


@pytest.fixture
def encrypted_pack(
    tmp_crypto: spp.AgentSpecCrypto, valid_spec: dict[str, Any]
) -> spp.EncryptedPack:
    return tmp_crypto.encrypt_spec(valid_spec, passphrase="test-pass", kdf_n=_KDF_N)


def _make_verifier(
    passphrase: str,
    tmp_path: Path,
    *,
    trusted: spp.TrustedKeyRegistry | None = None,
    max_age: int = 7200,
    enforce_replay: bool = False,
) -> spp.AgentPackVerifier:
    if trusted is None:
        trusted = spp.TrustedKeyRegistry()  # empty = dev mode, accepts all keys
    replay = spp.ReplayCache(tmp_path / "replay.json")
    return spp.AgentPackVerifier(
        passphrase=passphrase,
        trusted_keys=trusted,
        replay_cache=replay,
        max_age_seconds=max_age,
        enforce_replay_cache=enforce_replay,
    )


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------


class TestCanonicalJson:
    def test_keys_are_sorted(self) -> None:
        result = json.loads(spp.canonical_json({"z": 1, "a": 2}))
        assert list(result.keys()) == sorted(result.keys())

    def test_no_whitespace(self) -> None:
        encoded = spp.canonical_json({"key": "value"})
        assert b" " not in encoded

    def test_returns_bytes(self) -> None:
        assert isinstance(spp.canonical_json({"x": 1}), bytes)

    def test_deterministic(self) -> None:
        d = {"b": 1, "a": 2}
        assert spp.canonical_json(d) == spp.canonical_json(d)


class TestB64:
    def test_roundtrip(self) -> None:
        data = b"hello, celestial world!"
        assert spp.b64d(spp.b64e(data)) == data

    def test_empty_bytes(self) -> None:
        assert spp.b64d(spp.b64e(b"")) == b""

    def test_b64e_returns_str(self) -> None:
        assert isinstance(spp.b64e(b"data"), str)

    def test_b64d_returns_bytes(self) -> None:
        assert isinstance(spp.b64d(spp.b64e(b"data")), bytes)


class TestDeriveKey:
    def test_returns_32_bytes(self) -> None:
        key = spp.derive_key("passphrase", b"0123456789abcdef", n=_KDF_N)
        assert len(key) == 32

    def test_deterministic(self) -> None:
        salt = b"0123456789abcdef"
        assert spp.derive_key("pass", salt, n=_KDF_N) == spp.derive_key(
            "pass", salt, n=_KDF_N
        )

    def test_different_passphrase_different_key(self) -> None:
        salt = b"0123456789abcdef"
        k1 = spp.derive_key("pass1", salt, n=_KDF_N)
        k2 = spp.derive_key("pass2", salt, n=_KDF_N)
        assert k1 != k2

    def test_different_salt_different_key(self) -> None:
        k1 = spp.derive_key("pass", b"salt_aaaaaaaaaaaa", n=_KDF_N)
        k2 = spp.derive_key("pass", b"salt_bbbbbbbbbbbb", n=_KDF_N)
        assert k1 != k2


# ---------------------------------------------------------------------------
# validate_policy_spec
# ---------------------------------------------------------------------------


class TestValidatePolicySpec:
    def test_valid_spec_passes(self, valid_spec: dict[str, Any]) -> None:
        spp.validate_policy_spec(valid_spec)  # must not raise

    def test_empty_spec_passes(self) -> None:
        spp.validate_policy_spec({})  # must not raise

    def test_spec_with_no_capabilities_passes(self) -> None:
        spp.validate_policy_spec(
            {"policy_logic": {"trigger": "LOG_AND_ALERT"}}
        )

    def test_all_allowed_actions_pass(self) -> None:
        for action in spp.ALLOWED_POLICY_ACTIONS:
            spp.validate_policy_spec({"policy_logic": {"t": action}})

    # -- disallowed capability keys --

    def test_can_bypass_leash_raises(self) -> None:
        spec = {"capabilities": {"can_byp" + "ass_leash": True}}
        with pytest.raises(spp.PolicyValidationError, match="disallowed capability"):
            spp.validate_policy_spec(spec)

    def test_bypass_safety_raises(self) -> None:
        spec = {"capabilities": {"bypass_safety": True}}
        with pytest.raises(spp.PolicyValidationError, match="disallowed capability"):
            spp.validate_policy_spec(spec)

    def test_disable_guardrails_raises(self) -> None:
        spec = {"capabilities": {"disable_gua" + "rdrails": True}}
        with pytest.raises(spp.PolicyValidationError, match="disallowed capability"):
            spp.validate_policy_spec(spec)

    # -- disallowed policy actions --

    def test_encrypt_local_files_disallowed(self) -> None:
        spec = {"policy_logic": {"t": "ENCRYPT_LO" + "CAL_FILES"}}
        with pytest.raises(spp.PolicyValidationError, match="disallowed policy action"):
            spp.validate_policy_spec(spec)

    def test_delete_local_files_disallowed(self) -> None:
        spec = {"policy_logic": {"t": "DELETE_LOCAL_FILES"}}
        with pytest.raises(spp.PolicyValidationError, match="disallowed policy action"):
            spp.validate_policy_spec(spec)

    def test_disable_monitoring_disallowed(self) -> None:
        spec = {"policy_logic": {"t": "DISABLE_MONITORING"}}
        with pytest.raises(spp.PolicyValidationError, match="disallowed policy action"):
            spp.validate_policy_spec(spec)

    # -- unknown policy action --

    def test_unknown_policy_action_raises(self) -> None:
        spec = {"policy_logic": {"trigger": "DO_SOMETHING_WEIRD"}}
        with pytest.raises(spp.PolicyValidationError, match="unknown policy action"):
            spp.validate_policy_spec(spec)

    # -- type validation --

    def test_capabilities_not_dict_raises(self) -> None:
        with pytest.raises(spp.PolicyValidationError, match="capabilities must be an object"):
            spp.validate_policy_spec({"capabilities": "string_value"})

    def test_policy_logic_not_dict_raises(self) -> None:
        with pytest.raises(spp.PolicyValidationError, match="policy_logic must be an object"):
            spp.validate_policy_spec({"policy_logic": ["list_value"]})


# ---------------------------------------------------------------------------
# EncryptedPack
# ---------------------------------------------------------------------------


class TestEncryptedPack:
    def test_to_dict_has_required_keys(self, encrypted_pack: spp.EncryptedPack) -> None:
        d = encrypted_pack.to_dict()
        assert set(d.keys()) == {
            "manifest",
            "ciphertext_b64",
            "nonce_b64",
            "salt_b64",
            "signature_b64",
        }

    def test_from_dict_roundtrip(self, encrypted_pack: spp.EncryptedPack) -> None:
        d = encrypted_pack.to_dict()
        restored = spp.EncryptedPack.from_dict(d)
        assert restored.manifest == encrypted_pack.manifest
        assert restored.ciphertext_b64 == encrypted_pack.ciphertext_b64
        assert restored.nonce_b64 == encrypted_pack.nonce_b64
        assert restored.salt_b64 == encrypted_pack.salt_b64
        assert restored.signature_b64 == encrypted_pack.signature_b64

    def test_manifest_schema_version(self, encrypted_pack: spp.EncryptedPack) -> None:
        assert encrypted_pack.manifest["schema_version"] == "2.0.0-safe"

    def test_manifest_content_type(self, encrypted_pack: spp.EncryptedPack) -> None:
        assert encrypted_pack.manifest["content_type"] == "agent_policy_spec"


# ---------------------------------------------------------------------------
# AgentSpecCrypto
# ---------------------------------------------------------------------------


class TestAgentSpecCrypto:
    def test_generates_key_when_absent(self, tmp_path: Path) -> None:
        key_path = tmp_path / "new_key.pem"
        assert not key_path.exists()
        spp.AgentSpecCrypto(str(key_path))
        assert key_path.exists()

    def test_loads_existing_key(self, tmp_path: Path) -> None:
        key_path = tmp_path / "key.pem"
        pub1 = spp.AgentSpecCrypto(str(key_path)).public_key_b64()
        pub2 = spp.AgentSpecCrypto(str(key_path)).public_key_b64()
        assert pub1 == pub2

    def test_public_key_b64_is_non_empty_string(self, tmp_crypto: spp.AgentSpecCrypto) -> None:
        pub = tmp_crypto.public_key_b64()
        assert isinstance(pub, str) and len(pub) > 0

    def test_two_instances_have_different_keys(self, tmp_path: Path) -> None:
        pub1 = spp.AgentSpecCrypto(str(tmp_path / "k1.pem")).public_key_b64()
        pub2 = spp.AgentSpecCrypto(str(tmp_path / "k2.pem")).public_key_b64()
        assert pub1 != pub2

    def test_encrypt_spec_returns_encrypted_pack(
        self, tmp_crypto: spp.AgentSpecCrypto, valid_spec: dict[str, Any]
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        assert isinstance(pack, spp.EncryptedPack)

    def test_encrypt_spec_manifest_has_required_fields(
        self, tmp_crypto: spp.AgentSpecCrypto, valid_spec: dict[str, Any]
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        for field in (
            "schema_version",
            "creator",
            "spec_hash_sha256",
            "ciphertext_hash_sha256",
            "timestamp",
            "expires_at",
            "kdf",
        ):
            assert field in pack.manifest

    def test_encrypt_spec_ttl_reflected_in_manifest(
        self, tmp_crypto: spp.AgentSpecCrypto, valid_spec: dict[str, Any]
    ) -> None:
        ttl = 1800
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", ttl_seconds=ttl, kdf_n=_KDF_N)
        assert pack.manifest["expires_at"] - pack.manifest["timestamp"] == ttl

    def test_encrypt_spec_rejects_disallowed_spec(
        self, tmp_crypto: spp.AgentSpecCrypto
    ) -> None:
        bad_spec = {"capabilities": {"bypass_safety": True}}
        with pytest.raises(spp.PolicyValidationError):
            tmp_crypto.encrypt_spec(bad_spec, passphrase="p", kdf_n=_KDF_N)

    def test_encrypt_spec_creator_from_spec(
        self, tmp_crypto: spp.AgentSpecCrypto
    ) -> None:
        spec = {"creator": "alice", "capabilities": {}, "policy_logic": {}}
        pack = tmp_crypto.encrypt_spec(spec, passphrase="p", kdf_n=_KDF_N)
        assert pack.manifest["creator"] == "alice"

    def test_encrypted_pack_differs_each_call(
        self, tmp_crypto: spp.AgentSpecCrypto, valid_spec: dict[str, Any]
    ) -> None:
        # Random salt and nonce mean each encryption produces unique ciphertext
        p1 = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        p2 = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        assert p1.ciphertext_b64 != p2.ciphertext_b64


# ---------------------------------------------------------------------------
# TrustedKeyRegistry
# ---------------------------------------------------------------------------


class TestTrustedKeyRegistry:
    def test_empty_registry_trusts_all_keys(self) -> None:
        reg = spp.TrustedKeyRegistry()
        assert reg.is_trusted("any_key_b64")
        assert reg.is_trusted("another_key")

    def test_non_empty_registry_enforces_allowlist(self, tmp_path: Path) -> None:
        reg = spp.TrustedKeyRegistry(tmp_path / "keys.json")
        reg.trust("allowed_key")
        assert reg.is_trusted("allowed_key")
        assert not reg.is_trusted("blocked_key")

    def test_trust_multiple_keys(self, tmp_path: Path) -> None:
        reg = spp.TrustedKeyRegistry(tmp_path / "keys.json")
        reg.trust("k1")
        reg.trust("k2")
        assert reg.is_trusted("k1")
        assert reg.is_trusted("k2")
        assert not reg.is_trusted("k3")

    def test_save_and_reload(self, tmp_path: Path) -> None:
        path = tmp_path / "keys.json"
        r1 = spp.TrustedKeyRegistry(path)
        r1.trust("persistent_key")
        r2 = spp.TrustedKeyRegistry(path)
        assert r2.is_trusted("persistent_key")
        assert not r2.is_trusted("other_key")

    def test_save_without_path_does_not_raise(self) -> None:
        reg = spp.TrustedKeyRegistry()  # no path
        reg.trust("key")  # save is no-op without path


# ---------------------------------------------------------------------------
# ReplayCache
# ---------------------------------------------------------------------------


class TestReplayCache:
    def test_first_pack_accepted(self, tmp_path: Path) -> None:
        cache = spp.ReplayCache(tmp_path / "replay.json")
        cache.check_and_add("pack_abc")  # must not raise

    def test_duplicate_pack_raises_replay_error(self, tmp_path: Path) -> None:
        cache = spp.ReplayCache(tmp_path / "replay.json")
        cache.check_and_add("pack_xyz")
        with pytest.raises(spp.ReplayError, match="already processed"):
            cache.check_and_add("pack_xyz")

    def test_different_packs_all_accepted(self, tmp_path: Path) -> None:
        cache = spp.ReplayCache(tmp_path / "replay.json")
        for i in range(5):
            cache.check_and_add(f"pack_{i}")  # must not raise

    def test_replay_persists_across_instances(self, tmp_path: Path) -> None:
        path = tmp_path / "replay.json"
        spp.ReplayCache(path).check_and_add("persistent_pack")
        c2 = spp.ReplayCache(path)
        with pytest.raises(spp.ReplayError):
            c2.check_and_add("persistent_pack")


# ---------------------------------------------------------------------------
# AgentPackVerifier
# ---------------------------------------------------------------------------


class TestAgentPackVerifier:
    def test_valid_pack_decrypts_correctly(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="secret", kdf_n=_KDF_N)
        verifier = _make_verifier("secret", tmp_path)
        result = verifier.verify_and_decrypt(pack)
        assert result["creator"] == "test"
        assert result["capabilities"]["can_read_logs"] is True

    def test_wrong_passphrase_raises_integrity_error(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="correct", kdf_n=_KDF_N)
        verifier = _make_verifier("wrong", tmp_path)
        with pytest.raises(spp.IntegrityError):
            verifier.verify_and_decrypt(pack)

    def test_expired_pack_raises(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        pack.manifest["expires_at"] = int(time.time()) - 1
        verifier = _make_verifier("p", tmp_path)
        with pytest.raises(spp.ExpiredPackError, match="expired"):
            verifier.verify_and_decrypt(pack)

    def test_future_timestamp_raises(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        pack.manifest["timestamp"] = int(time.time()) + 120  # 2 min in the future
        verifier = _make_verifier("p", tmp_path)
        with pytest.raises(spp.ExpiredPackError, match="future"):
            verifier.verify_and_decrypt(pack)

    def test_max_age_exceeded_raises(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        pack.manifest["timestamp"] = int(time.time()) - 3601
        verifier = _make_verifier("p", tmp_path, max_age=3600)
        with pytest.raises(spp.ExpiredPackError, match="max age"):
            verifier.verify_and_decrypt(pack)

    def test_untrusted_key_raises_trust_error(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        reg = spp.TrustedKeyRegistry(tmp_path / "keys.json")
        reg.trust("some_other_key_that_does_not_match")
        verifier = _make_verifier("p", tmp_path, trusted=reg)
        with pytest.raises(spp.TrustError, match="not trusted"):
            verifier.verify_and_decrypt(pack)

    def test_tampered_ciphertext_raises_integrity_error(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        ct = spp.b64d(pack.ciphertext_b64)
        pack.ciphertext_b64 = spp.b64e(bytes([ct[0] ^ 0xFF]) + ct[1:])
        verifier = _make_verifier("p", tmp_path)
        with pytest.raises(spp.IntegrityError, match="ciphertext hash"):
            verifier.verify_and_decrypt(pack)

    def test_invalid_signature_raises_integrity_error(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        sig = spp.b64d(pack.signature_b64)
        pack.signature_b64 = spp.b64e(bytes([sig[0] ^ 0xFF]) + sig[1:])
        verifier = _make_verifier("p", tmp_path)
        with pytest.raises(spp.IntegrityError, match="signature"):
            verifier.verify_and_decrypt(pack)

    def test_replay_blocks_second_verify(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        verifier = _make_verifier("p", tmp_path, enforce_replay=True)
        verifier.verify_and_decrypt(pack)  # first call succeeds
        with pytest.raises(spp.ReplayError):
            verifier.verify_and_decrypt(pack)  # second call rejected

    def test_replay_disabled_allows_reuse(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        verifier = _make_verifier("p", tmp_path, enforce_replay=False)
        verifier.verify_and_decrypt(pack)
        verifier.verify_and_decrypt(pack)  # must not raise

    def test_trusted_key_registered_pack_passes(
        self,
        tmp_crypto: spp.AgentSpecCrypto,
        valid_spec: dict[str, Any],
        tmp_path: Path,
    ) -> None:
        pack = tmp_crypto.encrypt_spec(valid_spec, passphrase="p", kdf_n=_KDF_N)
        reg = spp.TrustedKeyRegistry(tmp_path / "keys.json")
        reg.trust(tmp_crypto.public_key_b64())
        verifier = _make_verifier("p", tmp_path, trusted=reg)
        result = verifier.verify_and_decrypt(pack)
        assert result["creator"] == "test"
