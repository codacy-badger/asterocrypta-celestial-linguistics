# GitHub Models Setup

This repository is configured for GitHub Models prompt development, lightweight evaluation, and manual model smoke tests.

## What was added

| Path | Purpose |
|---|---|
| `.github/prompts/asterocrypta_assistant.prompt.yml` | Main repository prompt for the Asterocrypta assistant |
| `.github/workflows/github-models.yml` | Validates prompt files on PRs and runs manual model smoke tests |
| `examples/github_models_chat.py` | Minimal Python example using the GitHub Models inference endpoint |
| `scripts/validate_prompts.py` | Local/CI YAML validator for `.prompt.yml` and `.prompt.yaml` files |
| `requirements-github-models.txt` | Dependencies for the Python model example and prompt validator |

## Enable GitHub Models

1. Open the repository on GitHub.
2. Go to **Settings**.
3. Open **Models** in the sidebar.
4. Enable GitHub Models for the repository.
5. Use the **Models** tab to view, test, compare, and evaluate prompt files.

## Prompt file

Main prompt:

```text
.github/prompts/asterocrypta_assistant.prompt.yml
```

The prompt uses:

- `openai/gpt-4.1`
- Low-medium temperature for practical, stable output
- A clear safety boundary separating celestial/conlang presentation from real security claims
- Test data for README, safety, and project-explanation tasks
- Basic string evaluators for safe/auditable wording

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-github-models.txt
python scripts/validate_prompts.py
```

To call GitHub Models locally:

```bash
export GITHUB_TOKEN="YOUR_GITHUB_TOKEN_WITH_MODELS_READ_ACCESS"
python examples/github_models_chat.py "Explain Asterocrypta in one practical paragraph."
```

To switch models:

```bash
GITHUB_MODELS_MODEL="openai/gpt-4.1" python examples/github_models_chat.py "Summarize the project."
```

## Run in GitHub Actions

Use **Actions → GitHub Models → Run workflow**.

Inputs:

- `prompt`: the message to send to the model
- `model`: model identifier, defaulting to `openai/gpt-4.1`

The workflow uploads `github-models-output.txt` as an artifact.

## Safety rules for future prompts

Prompts in this repository should:

- Keep fantasy/celestial branding separate from engineering claims.
- Avoid unsupported claims such as unbreakable encryption or impossible decoding.
- Avoid destructive automation, credential theft, evasion, or hidden exfiltration.
- Prefer safe research prototypes, tests, docs, and auditable architecture.
- Keep secrets in environment variables, never in committed files.
