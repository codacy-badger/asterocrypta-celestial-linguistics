# Security Notes

## What this system is

A safe prototype for:

- symbolic celestial interface design
- encrypted agent policy packaging
- local provenance/audit trail
- cryptographic hygiene demonstrations

## What this system is not

It is not:

- an anti-forensics system
- a stealth communication channel
- a malware/ransomware component
- an undefeatable encryption system
- a safety-control bypass system
- a replacement for formal cryptographic review

## Removed by design

The following are intentionally excluded:

- safety-bypass capability toggles
- destructive local-file response actions
- covert message hiding
- invisible payload carriers
- untrusted self-signed policy acceptance

## Safe defaults

Unauthorized access response:

```json
{
  "on_unauthorized_access": "LOG_AND_ALERT",
  "on_integrity_failure": "SUSPEND_AGENT",
  "on_damage_detected": "REQUEST_HUMAN_REVIEW"
}
```

## Production checklist

- Use an HSM or cloud KMS for private keys.
- Enforce trusted public key registry.
- Enforce pack TTL.
- Store replay cache persistently.
- Rotate keys.
- Maintain signed append-only audit logs.
- Separate UI mystique from security claims.
