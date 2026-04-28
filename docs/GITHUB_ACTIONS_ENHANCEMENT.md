# GitHub Actions Enhancement Plan

This document maps the requested actions and Claude plugin references into a safe, useful automation stack for **Asterocrypta Celestial Linguistics**.

## Installed in this PR

| Area | Workflow | Actions used | Why |
|---|---|---|---|
| CI / repo health | `.github/workflows/ci.yml` | `mikefarah/yq@v4.53.2` | Validate repo structure, YAML, Python syntax, and safety-boundary phrases. |
| GitHub Pages | `.github/workflows/pages.yml` | `peaceiris/actions-gh-pages@v4.0.0` | Publish a lightweight visual project page from repo assets. |
| Releases | `.github/workflows/release.yml` | `softprops/action-gh-release@v3.0.0` | Package brand assets and docs on version tags. |
| LLM metadata | `.github/workflows/llms-txt.yml` | `demodrive-ai/llms-txt-action@v1.0.2`, `EndBug/add-and-commit@v10.0.0` | Generate/update `llms.txt` for AI-readable project context. |
| PR triage | `.github/workflows/pr-review.yml` | `sturdy-dev/codeball-action@v2.6.0`, `tushardhole/pr-review-agent@v1.0.1`, `PaawanBarach/AI-PR-Review@v0.6.2` | Optional PR signal and AI review. Non-blocking by design. |
| Dev container check | `.github/workflows/devcontainer.yml` | `devcontainers/ci@v0.3.1900000449` | Validate devcontainer builds when one is added. |
| README activity | `.github/workflows/readme-activity.yml` | `jamesgeorge007/github-activity-readme@v0.5.0` | Manual workflow to refresh activity blocks after markers are added. |

## Not installed as active workflows yet

Some requested actions are powerful but not appropriate as always-on default workflows for this repo.

| Action / plugin | Status | Reason |
|---|---|---|
| `appleboy/ssh-action@v1.2.5` | Documented only | Requires SSH secrets and can modify remote infrastructure. Keep manual/off by default. |
| `easingthemes/ssh-deploy@v6.0.1` | Documented only | Same remote-deploy risk. Use only after a deployment target exists. |
| `Apple-Actions/import-codesign-certs@v7.0.0` | Not installed | iOS signing is not relevant unless the repo gains an iOS app. |
| `yukiarrr/ios-build-action@v1.12.0` | Not installed | No iOS project exists. |
| `expo/expo-github-action@8.2.1` | Not installed | No Expo project exists. |
| `Zheng-Bote/cxx_docu_gen@v1.2.0` | Not installed | No C++23 source tree exists. |
| `fernandotonon/QtMeshEditor@2.30.0` | Not installed | No Qt/mesh editing source tree exists. |
| Claude plugin links: Fastly, Bright Data, PlanetScale | Documented only | These are Claude directory plugins, not GitHub Actions. They can inspire future docs/deployment integrations, but they cannot be dropped directly into `.github/workflows`. |

## Required repository secrets for optional AI actions

The PR review workflow is designed to continue even if optional AI tools fail. Add secrets only if you want those specific tools active.

Recommended secrets:

```text
OPENAI_API_KEY
GEMINI_API_KEY
ANTHROPIC_API_KEY
CODEBALL_TOKEN
```

For deployment workflows later:

```text
SSH_PRIVATE_KEY
SSH_HOST
SSH_USERNAME
SSH_TARGET
FASTLY_API_TOKEN
PLANETSCALE_SERVICE_TOKEN
BRIGHTDATA_API_TOKEN
```

## Safety policy for automation

Every workflow should follow these rules:

1. Use least-privilege `permissions`.
2. Avoid `pull_request_target` for untrusted code.
3. Keep AI review actions non-blocking until they are proven stable.
4. Never expose secrets to forked pull requests.
5. Do not add workflows that perform remote SSH deploys until a deployment target is confirmed.
6. Preserve the project safety boundary: no bypass toggles, hidden exfiltration, destructive file actions, or anti-analysis claims.
