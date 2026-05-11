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

## 5. Scoring Rules

A repository or contribution is graded against the recommendations above on a **0 – 100 compliance score** using fixed area weights and per-recommendation rules. The score is informational — it is intended to surface drift, not to gate merges by itself.

### 5.1 Area weights

| Area | Weight | Source section |
|------|--------|----------------|
| Celestial Conlang Design | **20** | §1 |
| Branded Visual Effects | **15** | §2 |
| Auditable Policy-Pack Tooling | **40** | §3 |
| General Project Hygiene | **25** | §4 |
| **Total** | **100** | |

Policy-pack tooling is weighted highest because it is the security-critical surface of the project; visual effects is weighted lowest because it is presentation-only and reversible.

### 5.2 Per-recommendation grading

Each bulleted recommendation in §1 – §4 is scored on three graded outcomes (Pass / Partial / Fail) plus a non-scoring **N/A** that excludes the recommendation from the denominator:

| Grade | Meaning | Numeric value |
|-------|---------|---------------|
| **Pass** | Recommendation is followed and verifiable in the repo | `1.0` |
| **Partial** | Followed in some files / branches but not consistently, or undocumented | `0.5` |
| **Fail** | Not followed, or evidence of the opposite practice | `0.0` |
| **N/A** | Recommendation does not apply to this contribution | excluded from denominator |

Per-area score (still expressed on the area's own weight scale):

```
area_score = (sum of grades for applicable recommendations / count of applicable recommendations) * area_weight
```

Total compliance score (normalised to 0 – 100 even when some areas are entirely N/A):

```
compliance_score = sum(area_score for each applicable area)
                 / sum(weight       for each applicable area)
                 * 100
```

If every area is applicable, the second denominator is 100 and the formula reduces to `sum(area_score) / 100 * 100 = sum(area_score)`. If only a subset of areas applies (e.g., a policy-pack-only contribution), the formula renormalises so the score still spans the full 0 – 100 range used by the bands in §5.4.

### 5.3 Verification rules

Each recommendation has an objective check that can be evaluated by either CI or human review. The check is whatever is most directly observable in the repo:

| Source | Check type | Example rule |
|--------|------------|--------------|
| **File exists** | `test -f path/to/file` | "Publish a `CONTRIBUTING.md`" → `test -f CONTRIBUTING.md` |
| **Schema match** | `jsonschema --instance F --schema S` | "Reject packs without TTL" → schema requires `expires_at` |
| **Pattern present** | `grep -q PATTERN file` | "Hash-chain your audit log" → `grep -q '"prev_hash"' evidence_mesh/*.py` |
| **Pattern absent** | `! grep -RE PATTERN .` | "Forbidden capabilities" → CI safety-boundary scan (`.github/workflows/repo-health.yml`) |
| **Config equals** | YAML/JSON key equality | "Use scrypt with production-grade parameters" → `scrypt.N >= 131072` |
| **Tool version pinned** | exact-version regex in `requirements.txt` | "Pin dependency versions" → `^[a-zA-Z0-9_-]+==[0-9]` |
| **Tool installed** | binary on `PATH` or workflow uses action | "Use Dependabot" → `.github/dependabot.yml` exists and validates |
| **Manual review** | reviewer attestation in PR description | "Document epoch-dependency" → reviewer confirms doc header |

Every rule SHOULD prefer an automated check (the first six rows). Manual-review rules MUST cite the reviewer who attested to the grade in a PR comment so the score remains auditable.

### 5.4 Bands

The numeric score maps to four reporting bands. Boundaries use `≥` / `<` so non-integer scores fall unambiguously into exactly one band:

| Band | Score range | Action |
|------|-------------|--------|
| **Green** | `score ≥ 90` | No action required |
| **Amber** | `70 ≤ score < 90` | Open a follow-up issue per failing recommendation |
| **Red** | `50 ≤ score < 70` | Block release / tag; require remediation plan |
| **Black** | `score < 50` | Halt and escalate to maintainers; treat as an audit finding |

### 5.5 Worked example

Suppose a contribution touches policy-pack code only (§3 applies; §1, §2, §4 marked N/A):

| Recommendation | Grade | Value |
|----------------|-------|-------|
| Reject packs without TTL | Pass | 1.0 |
| Maintain a trusted-key registry | Partial | 0.5 |
| Deduplicate by ciphertext hash | Pass | 1.0 |
| Require human approval for sensitive capabilities | Pass | 1.0 |
| Use scrypt with production-grade parameters | Fail | 0.0 |
| Hash-chain your audit log | Pass | 1.0 |
| Automate schema validation in CI | Pass | 1.0 |

`area_score = (1.0 + 0.5 + 1.0 + 1.0 + 0.0 + 1.0 + 1.0) / 7 * 40 = 5.5 / 7 * 40 ≈ 31.4`

Applying the normalised total formula from §5.2 with §1, §2, §4 marked N/A so only the §3 weight (40) contributes to both numerator and denominator:

`compliance_score = 31.4 / 40 * 100 ≈ 78.6` → **Amber** (since `70 ≤ 78.6 < 90`), with the failing `scrypt parameters` rule logged as a follow-up.

### 5.6 Reporting format

Recommendation-compliance reports SHOULD be emitted as a JSON document so CI and Evidence Mesh can ingest them uniformly. The example below is illustrative — the angle-bracket placeholders (`<sha256-of-pr-head>`, `...`) are template stand-ins and would not pass schema validation as written; substitute real values when emitting an actual report:

```json
{
  "report_id": "rec-<sha256-of-pr-head>",
  "pr": "GoodshytGroup/asterocrypta-celestial-linguistics#123",
  "score": 78.6,
  "band": "amber",
  "areas": [
    {
      "name": "auditable-policy-pack-tooling",
      "weight": 40,
      "score": 31.4,
      "grades": [
        {"id": "ttl-required", "grade": "pass", "evidence": "schemas/safe_policy_pack.schema.json:expires_at"},
        {"id": "scrypt-params", "grade": "fail", "evidence": "phaseform/crypto.py:42 N=16384"}
      ]
    }
  ],
  "attestations": [
    {"recommendation": "document-epoch-dependency", "reviewer": "@GoodshytGroup", "comment_url": "..."}
  ]
}
```

The schema for this report lives at [`schemas/recommendation_compliance.schema.json`](../schemas/recommendation_compliance.schema.json) and is added in the same PR as this section so the report format has a machine-enforceable contract from day one.

---

## 6. Further Reading

- [Unicode CSUR — ConScript Unicode Registry](http://www.evertype.com/standards/csur/) — for assigning private-use code points to custom glyphs.
- [Omniglot Constructed Scripts](https://www.omniglot.com/conscripts/) — reference gallery of invented writing systems.
- [W3C SVG Specification](https://www.w3.org/TR/SVG2/) — authoritative reference for SVG rendering behaviour.
- [NIST SP 800-131A](https://csrc.nist.gov/publications/detail/sp/800-131a/rev-2/final) — guidance on approved cryptographic algorithm transitions.
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) — practical guidelines for key storage and rotation.
- [Celestial Mechanics and Astrodynamics Toolbox (CMAT)](https://github.com/poliastro/poliastro) — open-source astrodynamics library useful for epoch-based symbolic systems.
