"""GitHub Models chat example for Asterocrypta.

Usage:
    python examples/github_models_chat.py "Explain this repository in one paragraph."

Required environment:
    GITHUB_TOKEN=<token with access to GitHub Models>

Optional environment:
    GITHUB_MODELS_MODEL=<model id, defaults to openai/gpt-4.1>
"""

from __future__ import annotations

import os
import sys

from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential

GITHUB_MODELS_ENDPOINT = "https://models.github.ai/inference"
DEFAULT_MODEL = "openai/gpt-4.1"

SYSTEM_PROMPT = """You are the Asterocrypta repository assistant.
Explain the project clearly, keep creative celestial language separate from real security claims, and avoid unsafe or unsupported claims.
"""


def build_client() -> ChatCompletionsClient:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN environment variable.")

    return ChatCompletionsClient(
        endpoint=GITHUB_MODELS_ENDPOINT,
        credential=AzureKeyCredential(token),
    )


def complete_chat(user_prompt: str, model: str) -> str:
    client = build_client()
    response = client.complete(
        messages=[
            SystemMessage(SYSTEM_PROMPT),
            UserMessage(user_prompt),
        ],
        temperature=0.35,
        top_p=0.9,
        model=model,
    )
    return response.choices[0].message.content or ""


def main() -> int:
    prompt = " ".join(sys.argv[1:]).strip()
    if not prompt:
        print("Usage: python examples/github_models_chat.py '<your prompt>'", file=sys.stderr)
        return 2

    model = os.environ.get("GITHUB_MODELS_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    try:
        print(complete_chat(prompt, model=model))
    except Exception as exc:  # Keep CLI boundary readable for first-time setup.
        print(f"GitHub Models request failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
