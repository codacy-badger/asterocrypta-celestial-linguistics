# Security Notes

## Reporting a vulnerability

Open a [GitHub Security Advisory](https://github.com/GoodshytGroup/asterocrypta-celestial-linguistics/security/advisories/new) to report a vulnerability privately. Do not open a public issue for security matters.

Include:
- A description of the issue and its impact
- Steps to reproduce or a proof-of-concept
- Affected files or components

## Cryptography scope

`secure_policy_pack.py` uses Ed25519 signatures, AES-GCM encryption, and scrypt key derivation for **local demo purposes only**. It is not a production cryptographic library. For production use, replace the signer and KEM interfaces with vetted ML-KEM and ML-DSA/SLH-DSA implementations.

## Policy-pack safety boundary

The `validate_policy_spec` function enforces an explicit allow-list of policy actions and rejects any capability keys or actions associated with safety bypass. The CI safety boundary scan (`ci.yml`) checks that these disallowed strings do not appear as active logic in source files.

## CVE-2026-31431 (Copy Fail)

A mitigation runbook for CVE-2026-31431 is available at `docs/security/CVE-2026-31431-COPYFAIL.md`. The mitigation script is at `scripts/security/mitigate-copyfail-cve-2026-31431.sh`.

## Secrets

- Never commit `.env`, private keys, or API tokens.
- The `.gitignore` excludes `.env`, `.keys/`, and `.asterocrypta_approvals.jsonl`.
- See `.env.example` for the required environment variables.
