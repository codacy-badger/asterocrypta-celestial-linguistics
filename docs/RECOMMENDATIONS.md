# Recommendations

A curated set of recommendations for working with the Asterocrypta Celestial Linguistics toolkit — covering conlang design, visual effects, and auditable policy-pack tooling.

---

## 1. Celestial Conlang Design

### Tools & Libraries
| Tool | Purpose | Notes |
|------|---------|-------|
| [Glyphmaker](https://www.kreativekorp.com/software/fontforge/) / FontForge | Designing custom glyph sets | Open-source; supports custom Unicode ranges |
| [Inkscape](https://inkscape.org/) | SVG-based glyph authoring | Ideal for scalable celestial symbol design |
| [Omegat](https://omegat.org/) | Translation memory and glossary management | Useful when building cross-script vocabulary |
| [Lex.py / PLY](https://ply.readthedocs.io/) | Tokenising conlang grammar rules in Python | Lightweight parser toolkit |
| [NLTK](https://www.nltk.org/) | Linguistic feature extraction and analysis | Good for building phoneme tables and morphology trees |

### Best Practices
- **Define a canonical glyph registry** (`schemas/glyph_registry.json`) early; treat glyph IDs as stable identifiers that never change once published.
- **Separate semantic meaning from visual rendering**: store semantic metadata (epoch, phase, density) in JSON; derive SVG paths programmatically.
- **Version your grammar**: use SemVer (e.g., `v1.2.0`) and include a `CHANGELOG` entry whenever phonotactic or morphological rules are altered.
- **Maintain a readable transliteration**: every glyph should map to at least one ASCII/Latin representation so tools that cannot render SVG remain functional.
- **Document epoch-dependency**: if symbol meaning varies by celestial epoch, record the reference epoch in each document header.

---

## 2. Branded Visual Effects

### Tools & Libraries
| Tool | Purpose | Notes |
|------|---------|-------|
| [SVG.js](https://svgjs.dev/) | Lightweight SVG animation | Well-suited for glyph-orbit animations |
| [GreenSock (GSAP)](https://greensock.com/gsap/) | High-performance CSS/SVG animation | Free tier covers most research-UI needs |
| [D3.js](https://d3js.org/) | Data-driven SVG rendering | Good for constellation and evidence-mesh visualisations |
| [Lottie](https://airbnb.io/lottie/) | JSON-based vector animation | Export from Adobe After Effects; plays in browsers and native apps |
| [PostCSS](https://postcss.org/) | CSS transformation pipeline | Use to auto-prefix celestial UI stylesheets |

### Best Practices
- **Design at 24 px and 48 px first**: establish glyph legibility at small sizes before scaling to banner/social-card dimensions.
- **Use CSS custom properties for brand tokens**: centralise colours, stroke widths, and glow radii in `:root {}` so a single variable change re-skins every effect.
- **Keep animation optional**: wrap motion in `@media (prefers-reduced-motion: reduce)` to respect accessibility settings.
- **Export SVGs with `viewBox` only** (no hard-coded `width`/`height`): this makes assets responsive without JavaScript.
- **Test against both light and dark themes**: celestial glyphs that rely only on low-contrast strokes become invisible on dark backgrounds.

---

## 3. Auditable Policy-Pack Tooling

### Tools & Libraries
| Tool | Purpose | Notes |
|------|---------|-------|
| [PyNaCl](https://pynacl.readthedocs.io/) | Ed25519 signing & NaCl-family encryption | Recommended over raw `cryptography` for high-level policy signing |
| [cryptography (Python)](https://cryptography.io/) | AES-GCM, scrypt, X.509 | Use for low-level pack encryption; FIPS-validated backends available |
| [jsonschema](https://python-jsonschema.readthedocs.io/) | JSON Schema validation | Validate policy packs against `schemas/safe_policy_pack.schema.json` |
| [SQLite + SQLAlchemy](https://www.sqlalchemy.org/) | Evidence Mesh persistence | Append-only audit tables; enable WAL mode for concurrent readers |
| [structlog](https://www.structlog.org/) | Structured JSON logging | Prefer over plain `logging`; pairs well with log-aggregation pipelines |
| [pytest](https://docs.pytest.org/) | Unit and integration testing | Use `pytest-cov` to enforce ≥ 80% coverage on crypto paths |

### Best Practices
- **Reject packs without TTL**: every policy pack must include an `expires_at` field; refuse any pack that is expired or has no expiry set.
- **Maintain a trusted-key registry** (`schemas/trusted_keys.json`): never trust a public key that is embedded in the pack itself without an out-of-band registry entry.
- **Deduplicate by ciphertext hash**: store `(pack_id, sha256(ciphertext))` in the Evidence Mesh to prevent replay attacks.
- **Require human approval for sensitive capabilities**: any capability in the `HIGH_RISK` tier (e.g., `can_write_external`, `can_revoke_session`) must go through an approval workflow before the pack is executed.
- **Use scrypt with production-grade parameters** (N ≥ 2^17 = 131072, r = 8, p = 1) in production; document separate dev-profile parameters in `schemas/kdf_profiles.json`.
- **Hash-chain your audit log**: each Evidence Mesh entry should include a `prev_hash` field linking it to the previous record, making tampering detectable.
- **Automate schema validation in CI**: add a GitHub Actions step that runs `jsonschema` against every policy-pack JSON file in the repository.

---

## 4. General Project Hygiene

- **Pin dependency versions** in `requirements.txt` (use exact versions, e.g., `cryptography==42.0.8`) and regenerate periodically with `pip-audit` to catch CVEs.
- **Use Dependabot** (`.github/dependabot.yml`) to receive automatic PRs for outdated dependencies.
- **Add a `SECURITY_NOTES.md`** that describes the threat model: who the trusted parties are, what the pack signing keys protect, and how to report vulnerabilities.
- **Publish a `CONTRIBUTING.md`** that includes a mandatory security review checklist for any PR that touches cryptographic or policy-execution code.
- **Adopt semantic versioning** for the entire toolkit: bump major version when the glyph registry schema, policy-pack schema, or key-derivation parameters change in a breaking way.

---

## 5. Further Reading

- [Unicode CSUR — ConScript Unicode Registry](http://www.evertype.com/standards/csur/) — for assigning private-use code points to custom glyphs.
- [Omniglot Constructed Scripts](https://www.omniglot.com/conscripts/) — reference gallery of invented writing systems.
- [W3C SVG Specification](https://www.w3.org/TR/SVG2/) — authoritative reference for SVG rendering behaviour.
- [NIST SP 800-131A](https://csrc.nist.gov/publications/detail/sp/800-131a/rev-2/final) — guidance on approved cryptographic algorithm transitions.
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) — practical guidelines for key storage and rotation.
- [Celestial Mechanics and Astrodynamics Toolbox (CMAT)](https://github.com/poliastro/poliastro) — open-source astrodynamics library useful for epoch-based symbolic systems.
