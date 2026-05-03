<p align="center">
  <img width="2172" height="724" alt="image" src="https://github.com/user-attachments/assets/b33711ed-d22c-4e25-9aac-c7ee7c973958" />
</p>

<p align="center">
  <img alt="status" src="https://img.shields.io/badge/status-safe%20research%20prototype-22D3EE?style=for-the-badge">
  <img alt="design" src="https://img.shields.io/badge/design-celestial%20linguistics-8B5CF6?style=for-the-badge">
  <img alt="security" src="https://img.shields.io/badge/security-auditable%20policy%20packs-FDE68A?style=for-the-badge">
</p>
# Asterocrypta Celestial Linguistics

[![Codacy Badge](https://api.codacy.com/project/badge/Grade/f0ddd453b6654c2f9d187e3a6e9c9348)](https://app.codacy.com/gh/GoodshytGroup/asterocrypta-celestial-linguistics?utm_source=github.com&utm_medium=referral&utm_content=GoodshytGroup/asterocrypta-celestial-linguistics&utm_campaign=Badge_Grade)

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
  <img src="./assets/brand/logo.svg" alt="Asterocrypta logo" width="220" />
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

 <img width="1254" height="1254" alt="image" src="https://github.com/user-attachments/assets/8ebd9293-af19-43e5-9a27-c2ae179dae6c" />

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

## Project goals

1. **Explainable celestial conlang design** — Asterocrypta Noctis provides a symbolic glyph system for encoding meaning; every design choice is documented and reviewable.
2. **Auditable policy-pack tooling** — PhaseForm policy packs use standard cryptography (Ed25519 + AES-GCM); no magic, no black boxes.
3. **Evidence Mesh provenance** — A local SQLite audit log links every verified pack to its originating events.
4. **Firecrawl-powered file parsing** — Upload `.html`, `.htm`, `.pdf`, and other documents to extract structured markdown, summaries, or links via the Firecrawl v2 `/parse` endpoint.
5. **GitHub Models integration** — Repository-native prompt engineering with automated YAML validation and manual smoke-test workflows.

## Architecture overview

```
                ┌─────────────────────────────────────┐
                │   Asterocrypta Celestial Linguistics │
                └──────────────────┬──────────────────┘
                                   │
          ┌────────────────────────┼─────────────────────────┐
          ▼                        ▼                         ▼
 ┌────────────────┐    ┌──────────────────────┐   ┌──────────────────────┐
 │  Visual layer  │    │  Policy-pack layer   │   │  Firecrawl / AI layer│
 │                │    │                      │   │                      │
 │ • Brand assets │    │ • secure_policy_pack │   │ • /parse endpoint    │
 │ • CSS effects  │    │ • Ed25519 signing    │   │ • HTML / PDF extract │
 │ • Glyph SVGs   │    │ • AES-GCM encryption │   │ • GitHub Models chat │
 └────────────────┘    │ • TTL + replay cache │   │ • Prompt validation  │
                        └──────────┬───────────┘   └──────────────────────┘
                                   │
                        ┌──────────▼───────────┐
                        │   Evidence Mesh       │
                        │ (SQLite audit log)    │
                        └──────────────────────┘
```

Key components:

| Component | Path | Purpose |
|---|---|---|
| Firecrawl CLI | `examples/firecrawl_parse.py` | Upload & parse `.html`/`.pdf` files via Firecrawl v2 |
| Firecrawl skill | `SKILL.md` | Agent/MCP integration guide for Firecrawl |
| Policy packs | `secure_policy_pack.py` | Sign, encrypt, verify, and audit policy packs |
| Approval API | `approval_workflow_api.py` | Minimal HTTP API for human approval records |
| GitHub Models | `examples/github_models_chat.py` | Chat with the repository assistant via GitHub Models |
| Prompt validator | `scripts/validate_prompts.py` | CI validator for `.prompt.yml` files |
| CI workflow | `.github/workflows/` | Repository health, CodeQL, GitHub Models smoke test |

## Setup for new contributors

### Prerequisites

- Python 3.10 or later
- A [Firecrawl API key](https://www.firecrawl.dev) (free tier available) — needed for file parsing
- A GitHub personal access token with **Models: read** permission — needed for GitHub Models chat

### Install

```bash
# 1. Clone and create a virtual environment
git clone https://github.com/GoodshytGroup/asterocrypta-celestial-linguistics.git
cd asterocrypta-celestial-linguistics
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install core dependencies
pip install -r requirements.txt

# 3. (Optional) Install GitHub Models dependencies
pip install -r requirements-github-models.txt
```

### Configure secrets

```bash
# Firecrawl API key (required for file parsing)
export FIRECRAWL_API_KEY="fc-YOUR_API_KEY"

# GitHub token (required for GitHub Models chat)
export GITHUB_TOKEN="ghp_YOUR_TOKEN"
```

### Try the Firecrawl file parser

```bash
# Parse an HTML file → prints extracted markdown
python examples/firecrawl_parse.py assets/effects/demo.html

# Parse a PDF and request a summary as well
python examples/firecrawl_parse.py report.pdf --format markdown summary

# Write output to a file
python examples/firecrawl_parse.py page.html --output parsed.md
```

### Try the GitHub Models assistant

```bash
python examples/github_models_chat.py "Explain Asterocrypta in one paragraph."
```

### Validate prompt files

```bash
python scripts/validate_prompts.py
```

### Run the policy-pack demo

```bash
python secure_policy_pack.py --passphrase "change-this-long-passphrase"
```

## Firecrawl

This repo includes a ready-to-use `SKILL.md` for Firecrawl (web search/scrape/interact).

- **Skill file**: `SKILL.md`
- **File parser**: `examples/firecrawl_parse.py`
- **Install CLI**: `npx -y firecrawl-cli@latest init --all --browser`
- **MCP config** (example):

```json
{
  "mcpServers": {
    "firecrawl-mcp": {
      "command": "npx",
      "args": ["-y", "firecrawl-mcp"],
      "env": {
        "FIRECRAWL_API_KEY": "fc-YOUR_API_KEY"
      }
    }
  }
}
```

## Visual demo

Open this file in a browser:

```text
assets/effects/demo.html
```

## Brand assets

<p align="center">
  <<img width="1254" height="1254" alt="image" src="https://github.com/user-attachments/assets/1e064864-0018-4b94-b388-d306a0a8c6d4" />
>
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
<img width="1122" height="1402" alt="image" src="https://github.com/user-attachments/assets/38294463-f498-48c7-8e05-ec847679b41a" />
