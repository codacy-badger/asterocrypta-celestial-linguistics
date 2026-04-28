# GitHub Actions Playbook

This project uses a conservative workflow set by default. The repo is designed to look polished while keeping automation reviewable and low-risk.

## Enabled now

| Workflow | Purpose | Key action |
|---|---|---|
| `repo-health.yml` | Required file check + Python syntax check + unsafe literal scan | `actions/checkout@v4` |
| `pages.yml` | Publish a static docs/brand landing page | `peaceiris/actions-gh-pages@v4.0.0` |
| `release.yml` | Package brand kit and repository kit on tags | `softprops/action-gh-release@v3.0.0` |
| `dependabot.yml` | Weekly dependency updates for GitHub Actions and Python | GitHub Dependabot |

## Good candidates to add next

| Action | Suggested use | Notes |
|---|---|---|
| `demodrive-ai/llms-txt-action@v1.0.2` or `kevinnkansah/llms-txt-action@v1.1.1` | Auto-generate `llms.txt` | Current repo already has a manual `llms.txt`; use only after reviewing permissions. |
| `jamesgeorge007/github-activity-readme@v0.5.0` | Auto-update README activity section | Requires README markers and write permissions. |
| `peter-evans/create-pull-request@v8.1.1` | Convert generated docs/assets into reviewable PRs | Safer than pushing directly to `main`. |
| `EndBug/add-and-commit@v10.0.0` | Commit generated docs/assets | Use only inside trusted workflows with narrow paths. |
| `ncipollo/release-action@v1.21.0` | Alternative release manager | Current default is `softprops/action-gh-release`. |

## AI review actions: review before enabling

Several requested actions are AI/code-review agents. Do not enable them blindly on a private repository. Check:

- whether the action sends code to a third-party service;
- what secrets it requires;
- whether it runs on `pull_request` or `pull_request_target`;
- whether it can write comments, commits, or labels;
- whether it is pinned to a full commit SHA for supply-chain safety.

Recommended default: create a separate branch and test one AI review action at a time with read-only permissions first.

## Actions to avoid by default

Avoid SSH deployment and certificate import actions until the project has a real deployment target and a secrets policy:

- `appleboy/ssh-action`
- `easingthemes/ssh-deploy`
- `Apple-Actions/import-codesign-certs`
- mobile build actions that require signing keys

## Safe automation principle

Every workflow should answer three questions:

1. What files can it read?
2. What files can it write?
3. What external service receives repository content?
