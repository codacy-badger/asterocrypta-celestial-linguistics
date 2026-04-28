# Recommendations

This document provides recommendations for working with Asterocrypta Celestial Linguistics, covering celestial conlang design, policy-pack usage, and visual effects implementation.

## Celestial Conlang Design Recommendations

### Glyph System Design

1. **Use Established Glyph Families**: When creating new glyphs, work within the five core families:
   - **Nexus**: Connection and relationship symbols
   - **Drift**: Movement and temporal flow
   - **Mass**: Density and materiality
   - **Flare**: Energy and emission
   - **Veil**: Obscuration and boundary

2. **Maintain Rotation States**: Each glyph should support multiple rotation states (0°, 90°, 180°, 270°) to enable directional meaning.

3. **Apply Phase Marks Consistently**: Use phase marks to indicate temporal or cyclical aspects of glyph meaning.

4. **Document Semantic Clouds**: Each glyph should have multiple "semantic cloud" readings that are epoch-dependent and context-aware.

### Language Layer Best Practices

1. **Keep Transliterations Explicit**: Always provide clear transliteration from Asterocrypta Noctis to readable text.

2. **Avoid Anti-Analysis Claims**: This is an explainable conlang system - document the grammar, semantics, and meaning clearly.

3. **Use Epoch-Dependent Meanings Carefully**: Document how meanings shift across epochs to maintain consistency.

## Policy-Pack System Recommendations

### Security Best Practices

1. **Always Use Strong Passphrases**: Use passphrases with at least 20 characters for PhaseForm encrypted policy packs.

2. **Implement TTL Expiration**: Set appropriate Time-To-Live values on all policy packs to prevent indefinite validity.

3. **Maintain Trusted Key Registry**: Do not trust embedded public keys blindly - maintain a curated registry of trusted keys.

4. **Enable Replay Protection**: Always enable replay protection by tracking pack IDs and ciphertext hashes.

### Allowed Capabilities

When creating policy packs, use only safe capabilities:
- `can_generate_code`
- `can_read_telemetry`
- `can_write_audit_log`
- `can_schedule_tasks`
- `can_use_approved_integrations`

### Forbidden Capabilities

**Never** include these capabilities in policy packs:
- Any "bypass leash" or safety override mechanisms
- Covert persistence mechanisms
- Autonomous destructive actions
- Local file encryption/deletion as response logic
- Hidden exfiltration capabilities
- Self-modifying authority escalation

### Safe Policy Actions

Use these approved actions in your policy packs:
- `LOG_AND_ALERT`: Record and notify
- `REQUIRE_HUMAN_APPROVAL`: Gate sensitive operations
- `PAUSE_AND_QUARANTINE`: Halt suspicious activity
- `REVOKE_SESSION`: Terminate compromised sessions
- `INITIATE_RECOVERY_WORKFLOW`: Start recovery procedures

### Evidence Mesh Usage

1. **Store All Verified Packs**: Ingest all verified policy packs into the Evidence Mesh for audit trail.

2. **Record Provenance**: Always include complete provenance information (manifest hash, confidence interval, source reliability).

3. **Query for Governance**: Regularly query the Evidence Mesh for compliance and governance reporting.

## Visual Effects Implementation Recommendations

### SVG and Branding

1. **Use Consistent Celestial Themes**: Maintain the celestial/astronomical aesthetic across all visual assets.

2. **Provide Multiple Logo Variants**: Include logo.svg, logo-mark.svg, banner.svg, social-card.svg, and wordmark.svg.

3. **Create Accessible Animations**: Ensure visual effects are accessible and respect `prefers-reduced-motion`.

### Glyph Orbit Effects

1. **Optimize Performance**: Keep glyph orbit animations lightweight and GPU-accelerated where possible.

2. **Make Effects Configurable**: Allow users to customize orbit speed, glyph count, and visual intensity.

3. **Provide Demo Examples**: Include demo.html to showcase visual effects capabilities.

## GitHub Integration Recommendations

### Issue Templates

1. **Use Structured Templates**: Create specific templates for bug reports, design requests, and feature requests.

2. **Include Security Context**: Security-related issues should follow SECURITY_NOTES.md guidelines.

### Workflows

1. **Automate Repository Health Checks**: Use GitHub Actions to validate schema, run tests, and check policy pack integrity.

2. **Enable GitHub Pages**: Use Jekyll deployment for documentation and visual demos.

3. **Set Up Code Scanning**: Enable security scanning for dependencies and code vulnerabilities.

## Development Workflow Recommendations

### Directory Structure

Maintain this recommended structure:
```
/assets/brand/          # Brand assets (logos, banners)
/assets/effects/        # Visual effects kit
/docs/                  # Documentation
/schemas/               # JSON schemas for policy packs
/.github/ISSUE_TEMPLATE/ # Issue templates
/.github/workflows/     # CI/CD workflows
```

### Documentation

1. **Keep Documentation Updated**: Maintain BRAND_GUIDE.md, VISUAL_EFFECTS.md, and GITHUB_PROFILE_SNIPPET.md.

2. **Document Community Guidelines**: Update CONTRIBUTING.md, CODE_OF_CONDUCT.md, and SECURITY_NOTES.md.

### Python Package Development

1. **Use Virtual Environments**: Always work in isolated Python virtual environments.

2. **Pin Dependencies**: Maintain requirements.txt with specific version pins.

3. **Implement Modular Design**: Keep asterocrypta_noctis, phaseform, and evidence_mesh modules separate.

## Safety and Ethics Recommendations

### What to Build

Safe directions for this project:
- Defensive policy-pack systems with audit logging
- Explainable conlang/art-language with clear grammar
- Steganography detection and red-team benchmarks
- Research papers with proper citations and limitations sections

### What Not to Build

**Do not implement**:
- Zero-width-character steganography for concealment
- Hidden carrier payloads
- "Impossible to decode" systems
- Anti-forensics capabilities
- Detection evasion for malicious purposes
- Covert control infrastructure

### Safe Architecture Principle

The architecture should follow this flow:
```
Meaning/Task Idea
    ↓
Asterocrypta Symbolic Layer (visible, explainable)
    ↓
PhaseForm Encrypted Policy Pack (auditable)
    ↓
Trusted Verifier
    ↓
Evidence Mesh Provenance Record
    ↓
Audit/Query/Governance
```

## Research and Publication

1. **Prepare for arXiv**: Keep research artifacts in arXiv-safe LaTeX format.

2. **Include Limitations Sections**: Be transparent about system limitations.

3. **Cite Sources Properly**: Maintain proper citations for celestial CFT, QEC inspirations, and cryptographic methods.

4. **Share Responsibly**: This is a research toolkit - share findings with the security and linguistics communities.

## Getting Started

For new contributors:

1. Review the documentation currently available in this repository first.
2. If a future `CONTRIBUTING.md` guide or `/schemas/` directory is added, use those as the canonical onboarding references.
3. Experiment with any visual effects examples that are present in the repo.
4. Study the Asterocrypta Noctis glyph system described in the existing docs.
5. Note: the example command `python run_all.py --passphrase "your-passphrase" --reset` refers to planned/demo tooling and should not be treated as a required setup step unless `run_all.py` is added to this repository.

## Support and Community

- Report bugs through the repository's standard support channel (TODO: add `.github/ISSUE_TEMPLATE/bug_report.yml`).
- Request design changes through the repository's standard support channel (TODO: add `.github/ISSUE_TEMPLATE/design_request.yml`).
- Follow the project's community-interaction guidelines (TODO: add `CODE_OF_CONDUCT.md`).
- Use the project's security disclosure process once documented (TODO: add `SECURITY_NOTES.md`).

## Additional Resources

Planned architecture references and implementation ideas:
- PhaseForm encryption is planned to use Ed25519 signatures and AES-GCM
- Key derivation is planned to use scrypt with appropriate work factors
- Evidence Mesh is planned to use SQLite for local provenance storage
- Visual effects are expected to use SVG and JavaScript for glyph animations
