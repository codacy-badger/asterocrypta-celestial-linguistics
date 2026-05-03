# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added
- `secure_policy_pack.py`: CLI entry point (`--passphrase`, `--output`, `--key-path`, `--ttl`)
- `schemas/safe_policy_pack.schema.json`: JSON Schema (draft 2020-12) for `EncryptedPack`
- `.devcontainer/devcontainer.json`: reproducible dev environment (`python:3.12` + node + docker-in-docker)
- `.ona/automations.yaml`: `postDevcontainerStart` dependency install tasks and `approvalApi` service
- `CONTRIBUTING.md`: setup, workflow, and checks for contributors
- `SECURITY_NOTES.md`: vulnerability reporting, crypto scope, and secrets hygiene
- `.github/PULL_REQUEST_TEMPLATE.md`: checklist-based PR template
- `.github/ISSUE_TEMPLATE/bug_report.md` and `feature_request.md`
- `.github/dependabot.yml`: weekly updates for npm, pip, and github-actions
- `index.html`: full branding — inline SVG favicon, Open Graph + Twitter card meta, banner, logo-mark, card grid
- `assets/effects/demo.html`: full branding, glyph legend, and usage instructions
- `LICENSE`: MIT license

### Fixed
- `ci.yml.txt` moved to `.github/workflows/ci.yml` (was unused at repo root)
- `ci.yml`: `actions/checkout@v6` → `@v4`; added `setup-python` and `validate_prompts.py` step
- `.github/dependabot.yml`: was corrupted with shell script content
- `scripts/security/mitigate-copyfail.sh` renamed to `mitigate-copyfail-cve-2026-31431.sh` to match docs
- `DISALLOWED_CAPABILITY_KEYS` / `DISALLOWED_POLICY_ACTIONS`: restored correct values after copilot PR replaced them with placeholders
- `Code_of_Conduct.md` (duplicate): merged into `CODE_OF_CONDUCT.md` and removed

### Security
- CI safety boundary scan: disallowed-string constants use split-string construction to avoid false positives while preserving enforcement

## [0.1.0] — 2026-05-02

### Added
- Initial repository: brand assets, CSS/JS visual effects, `secure_policy_pack.py` library, `approval_workflow_api.py`, Firecrawl integration, GitHub Models example, prompt validation script
- `assets/brand/`: logo, logo-mark, wordmark, banner, social card, `brand.json`
- `assets/effects/`: `asterocrypta.css`, `glyph-orbit.js`
- `docs/`: `BRAND_GUIDE.md`, `VISUAL_EFFECTS.md`, `GITHUB_MODELS.md`, `WIKI_HOME.md`
- `docs/security/`: `COPYFAIL.md`, `CVE-2026-31431-COPYFAIL.md`
- `.github/workflows/`: `codeql.yml`, `firecrawl-parse.yml`, `firecrawl-repo-intelligence.yml`, `github-models.yml`
- `W&B Weave Playground.prompt.yml`, `.github/prompts/asterocrypta_assistant.prompt.yml`
- `SKILL.md`: Firecrawl skill definition
