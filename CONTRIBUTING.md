# Contributing

## Setup

```bash
git clone https://github.com/GoodshytGroup/asterocrypta-celestial-linguistics.git
cd asterocrypta-celestial-linguistics
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-github-models.txt
npm install
```

Copy `.env.example` to `.env` and fill in your keys before running any scripts that call external APIs.

## Workflow

1. Fork the repository and create a branch from `main`.
2. Make your changes. Keep commits focused — one logical change per commit.
3. Run the checks below before opening a pull request.
4. Open a PR against `main`. The CI suite runs automatically.

## Checks

```bash
# Python syntax
python -m compileall -q .

# Prompt file validation
python scripts/validate_prompts.py

# Policy-pack round-trip
python secure_policy_pack.py --passphrase "test-passphrase"
```

## Guidelines

- **Security**: Do not add capability keys or policy actions that bypass safety controls. The `validate_policy_spec` function in `secure_policy_pack.py` enforces the allow-list.
- **Secrets**: Never commit `.env`, private keys, or API tokens. The `.gitignore` covers the common cases.
- **Style**: Match the existing code style. No formatter is enforced; consistency with surrounding code is the standard.
- **Docs**: Update relevant files in `docs/` if your change affects behaviour described there. Do not add new markdown files for minor changes.

## Reporting issues

Open a GitHub issue. For security vulnerabilities, see `SECURITY_NOTES.md`.
