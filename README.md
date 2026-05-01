1: <p align="center">
2:   <img src="./assets/brand/banner.svg" alt="Asterocrypta Celestial Linguistics banner" width="100%" />
3: </p>
4: 
5: <p align="center">
6:   <img alt="status" src="https://img.shields.io/badge/status-safe%20research%20prototype-22D3EE?style=for-the-badge">
7:   <img alt="design" src="https://img.shields.io/badge/design-celestial%20linguistics-8B5CF6?style=for-the-badge">
8:   <img alt="security" src="https://img.shields.io/badge/security-auditable%20policy%20packs-FDE68A?style=for-the-badge">
9: </p>
10: 
11: # Asterocrypta Celestial Linguistics
12: 
13: [![Codacy Badge](https://api.codacy.com/project/badge/Grade/f0ddd453b6654c2f9d187e3a6e9c9348)](https://app.codacy.com/gh/GoodshytGroup/asterocrypta-celestial-linguistics?utm_source=github.com&utm_medium=referral&utm_content=GoodshytGroup/asterocrypta-celestial-linguistics&utm_campaign=Badge_Grade)
14: 
15: **Explainable celestial conlang design, branded visual effects, and auditable policy-pack tooling.**
16: 
17: Asterocrypta keeps the mythic interface and the security model separate:
18: 
19: ```text
20: mysterious visual language layer
21:         +
22: clear, reviewable security layer
23: ```
24: 
25: ## Highlights
26: 
27: | Area | Included |
28: |---|---|
29: | Brand identity | Logo, logo mark, wordmark, banner, social card, brand tokens |
30: | Visual effects | CSS hero, orbital rings, glyph pulse, tiny JS helper, browser demo |
31: | GitHub polish | README hero, badges, issue templates, PR template, repo-health workflow |
32: | Conlang layer | Asterocrypta Noctis glyph families, phase marks, semantic clouds |
33: | Policy tooling | Signed/encrypted packs, TTL, replay cache, trusted-key registry |
34: | Audit layer | SQLite Evidence Mesh records |
35: 
36: ## Directory map
37: 
38: ```text
39: assets/
40:   brand/
41:     logo.svg
42:     logo-mark.svg
43:     banner.svg
44:     social-card.svg
45:     wordmark.svg
46:     brand.json
47:   effects/
48:     asterocrypta.css
49:     glyph-orbit.js
50:     demo.html
51: docs/
52:   BRAND_GUIDE.md
53:   VISUAL_EFFECTS.md
54:   GITHUB_PROFILE_SNIPPET.md
55: schemas/
56:   safe_policy_pack.schema.json
57: .github/
58:   ISSUE_TEMPLATE/
59:   workflows/
60: asterocrypta_noctis/
61: phaseform/
62: evidence_mesh/
63: ```
64: 
65: ## Quick start
66: 
67: ```bash
68: python -m venv .venv
69: source .venv/bin/activate
70: pip install -r requirements.txt
71: python run_all.py --passphrase "change-this-long-passphrase" --reset
72: ```
73: 
74: ## Visual demo
75: 
76: Open this file in a browser:
77: 
78: ```text
79: assets/effects/demo.html
80: ```
81: 
82: ## Brand assets
83: 
84: <p align="center">
85:   <img src="./assets/brand/logo.svg" alt="Asterocrypta logo" width="220" />
86: </p>
87: 
88: Primary files:
89: 
90: - `assets/brand/logo.svg`
91: - `assets/brand/logo-mark.svg`
92: - `assets/brand/banner.svg`
93: - `assets/brand/social-card.svg`
94: - `assets/brand/wordmark.svg`
95: - `assets/brand/brand.json`
96: 
97: ## Safety boundary
98: 
99: This project does **not** implement malicious payload injection, bypass toggles, destructive local-file actions, hidden exfiltration, anti-analysis systems, or unsupported "impossible to decode" claims.
100: 
101: Asterocrypta is mysterious in presentation and clear in implementation.
102: 
103: ## Topics
104: 
105: `conlang` `visual-effects` `github-readme` `svg` `branding` `policy-packs` `audit-logging` `celestial-ui` `research-tooling`
106: 
107: ## Overview
108: 
109: **Asterocrypta Celestial Linguistics** is a visual research toolkit that combines:
110: - **Asterocrypta Noctis**: A celestial conlang (constructed language) with glyph families, rotation states, and epoch-dependent meanings
111: - **PhaseForm Policy Packs**: Auditable encrypted policy systems using Ed25519 signatures and AES-GCM encryption
112: - **Evidence Mesh**: Local provenance tracking for verified policy packs
113: - **Visual Effects Kit**: SVG and JavaScript-based celestial UI components
114: 
115: ## Recommendations
116: 
117: See [RECOMMENDATIONS.md](RECOMMENDATIONS.md) for comprehensive guidance on:
118: - Celestial conlang design best practices
119: - Policy-pack security recommendations
120: - Visual effects implementation guidelines
121: - Safe architecture principles
122: - Development workflow recommendations
123: 
124: ## Getting Started
125: 
126: This project follows a safe, auditable architecture:
127: ```
128: Meaning/Task Idea → Asterocrypta Symbolic Layer → PhaseForm Policy Pack →
129: Trusted Verifier → Evidence Mesh → Audit/Query/Governance
130: ```
131: 
132: For detailed setup instructions and usage examples, refer to the documentation in the `/docs` directory once available.
133: 
134: ## License
135: 
136: MIT License - See [LICENSE](LICENSE) for details.
137: 