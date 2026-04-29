<p align="center">
  <img src="https://github.com/user-attachments/assets/af28a80d-929c-4162-802e-61773e363a87" alt="Asterocrypta Celestial Linguistics banner" width="100%" />
</p>

<p align="center">
  <img alt="status" src="https://img.shields.io/badge/status-safe%20research%20prototype-22D3EE?style=for-the-badge">
  <img alt="design" src="https://img.shields.io/badge/design-celestial%20linguistics-8B5CF6?style=for-the-badge">
  <img alt="security" src="https://img.shields.io/badge/security-auditable%20policy%20packs-FDE68A?style=for-the-badge">
</p>

# Asterocrypta Celestial Linguistics

**Explainable celestial conlang design, branded visual effects, and auditable policy-pack tooling.**

Asterocrypta keeps the mythic interface and the security model separate:

```text
mysterious visual language layer
        +
clear, reviewable security layer
```

## Highlights

| Area | Included |
|---|---|
| Brand identity | Logo, logo mark, wordmark, banner, social card, brand tokens |
| Visual effects | CSS hero, orbital rings, glyph pulse, tiny JS helper, browser demo |
| GitHub polish | README hero, badges, issue templates, PR template, repo-health workflow |
| Conlang layer | Asterocrypta Noctis glyph families, phase marks, semantic clouds |
| Policy tooling | Signed/encrypted packs, TTL, replay cache, trusted-key registry |
| Audit layer | SQLite Evidence Mesh records |

## Directory map

```text
assets/
  brand/
    logo.svg
    logo-mark.svg
    banner.svg
    social-card.svg
    wordmark.svg
    brand.json
  effects/
    asterocrypta.css
    glyph-orbit.js
    demo.html
docs/
  BRAND_GUIDE.md
  VISUAL_EFFECTS.md
  GITHUB_PROFILE_SNIPPET.md
schemas/
  safe_policy_pack.schema.json
.github/
  ISSUE_TEMPLATE/
  workflows/
asterocrypta_noctis/
phaseform/
evidence_mesh/
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py --passphrase "change-this-long-passphrase" --reset
```

## Visual demo

Open this file in a browser:

```text
assets/effects/demo.html
```

## Brand assets

<p align="center">
  <img src="https://github.com/user-attachments/assets/60bca694-9bf0-4ed3-8e1b-3cf3b71c46a2" alt="Asterocrypta Ethical Orbit logo" width="300" />
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/bd5e9717-6341-4929-a6a7-709221b2a7bb" alt="Semantic Nebula" width="300" />
  &nbsp;&nbsp;
  <img src="https://github.com/user-attachments/assets/fca385d7-e204-4062-86ec-782e95db1a4d" alt="Celestial Grammar" width="300" />
</p>

Primary files:

- `assets/brand/logo.svg`
- `assets/brand/logo-mark.svg`
- `assets/brand/banner.svg`
- `assets/brand/social-card.svg`
- `assets/brand/wordmark.svg`
- `assets/brand/brand.json`

## Safety boundary

This project does **not** implement malicious payload injection, bypass toggles, destructive local-file actions, hidden exfiltration, anti-analysis systems, or unsupported "impossible to decode" claims.

Asterocrypta is mysterious in presentation and clear in implementation.

## Topics

`conlang` `visual-effects` `github-readme` `svg` `branding` `policy-packs` `audit-logging` `celestial-ui` `research-tooling`

## Overview

**Asterocrypta Celestial Linguistics** is a visual research toolkit that combines:
- **Asterocrypta Noctis**: A celestial conlang (constructed language) with glyph families, rotation states, and epoch-dependent meanings
- **PhaseForm Policy Packs**: Auditable encrypted policy systems using Ed25519 signatures and AES-GCM encryption
- **Evidence Mesh**: Local provenance tracking for verified policy packs
- **Visual Effects Kit**: SVG and JavaScript-based celestial UI components

## Recommendations

See [RECOMMENDATIONS.md](RECOMMENDATIONS.md) for comprehensive guidance on:
- Celestial conlang design best practices
- Policy-pack security recommendations
- Visual effects implementation guidelines
- Safe architecture principles
- Development workflow recommendations

## Getting Started

This project follows a safe, auditable architecture:
```
Meaning/Task Idea → Asterocrypta Symbolic Layer → PhaseForm Policy Pack →
Trusted Verifier → Evidence Mesh → Audit/Query/Governance
```

For detailed setup instructions and usage examples, refer to the documentation in the `/docs` directory once available.

## License

MIT License - See [LICENSE](LICENSE) for details.
