"""Validate GitHub Models prompt YAML files.

This script is intentionally lightweight. It checks that prompt files parse as YAML
and include the minimum fields needed for repository collaboration.
"""

from __future__ import annotations

from pathlib import Path
import sys

import yaml

PROMPT_PATTERNS = ("*.prompt.yml", "*.prompt.yaml")
REQUIRED_FIELDS = {"name", "description", "model", "messages"}


def iter_prompt_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for pattern in PROMPT_PATTERNS:
        files.extend(root.rglob(pattern))
    return sorted(set(files))


def validate_prompt(path: Path) -> list[str]:
    errors: list[str] = []

    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [f"{path}: invalid YAML: {exc}"]

    if not isinstance(data, dict):
        return [f"{path}: prompt file must contain a YAML mapping/object"]

    missing = sorted(REQUIRED_FIELDS - set(data))
    if missing:
        errors.append(f"{path}: missing required field(s): {', '.join(missing)}")

    messages = data.get("messages")
    if not isinstance(messages, list) or not messages:
        errors.append(f"{path}: messages must be a non-empty list")
    else:
        for index, message in enumerate(messages):
            if not isinstance(message, dict):
                errors.append(f"{path}: messages[{index}] must be an object")
                continue
            if message.get("role") not in {"system", "user", "assistant"}:
                errors.append(f"{path}: messages[{index}].role must be system, user, or assistant")
            if not isinstance(message.get("content"), str) or not message.get("content", "").strip():
                errors.append(f"{path}: messages[{index}].content must be non-empty text")

    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    prompt_files = iter_prompt_files(root)

    if not prompt_files:
        print("No GitHub Models prompt files found.")
        return 0

    all_errors: list[str] = []
    for prompt_file in prompt_files:
        all_errors.extend(validate_prompt(prompt_file))

    if all_errors:
        for error in all_errors:
            print(error, file=sys.stderr)
        return 1

    print(f"Validated {len(prompt_files)} prompt file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
