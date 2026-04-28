# Contributing

Contributions are welcome when they support the safe project scope:

- explainable conlang design
- visible UI effects
- repository branding
- audit logging
- safe policy schemas
- verifier hardening
- documentation

## Not accepted

Pull requests adding malicious payload injection, safety-bypass toggles, destructive local-file actions, hidden exfiltration, or unsupported security claims will be closed.

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py --passphrase "change-this-long-passphrase" --reset
```
