"""Strict envelope schema for encrypted policy packs."""

from __future__ import annotations

from jsonschema import Draft202012Validator

ENVELOPE_SCHEMA = {
    "type": "object",
    "required": ["manifest", "ciphertext_b64", "nonce_b64", "salt_b64", "signature_b64"],
    "additionalProperties": False,
    "properties": {
        "manifest": {
            "type": "object",
            "required": [
                "schema_version",
                "creator",
                "content_type",
                "public_key_b64",
                "spec_hash_sha256",
                "ciphertext_hash_sha256",
                "timestamp",
                "expires_at",
                "kdf",
            ],
            "additionalProperties": False,
            "properties": {
                "schema_version": {"type": "string"},
                "creator": {"type": "string"},
                "content_type": {"const": "agent_policy_spec"},
                "public_key_b64": {"type": "string"},
                "spec_hash_sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
                "ciphertext_hash_sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
                "timestamp": {"type": "integer"},
                "expires_at": {"type": "integer"},
                "kdf": {
                    "type": "object",
                    "required": ["name", "n", "r", "p"],
                    "additionalProperties": False,
                    "properties": {
                        "name": {"const": "scrypt"},
                        "n": {"type": "integer", "minimum": 16384},
                        "r": {"type": "integer", "minimum": 1},
                        "p": {"type": "integer", "minimum": 1},
                    },
                },
            },
        },
        "ciphertext_b64": {"type": "string"},
        "nonce_b64": {"type": "string"},
        "salt_b64": {"type": "string"},
        "signature_b64": {"type": "string"},
    },
}


def validate_envelope_shape(envelope: dict) -> None:
    validator = Draft202012Validator(ENVELOPE_SCHEMA)
    errors = sorted(validator.iter_errors(envelope), key=lambda e: list(e.path))
    if errors:
        raise ValueError(errors[0].message)
