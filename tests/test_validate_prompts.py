"""Tests for scripts/validate_prompts.py."""

from __future__ import annotations

from pathlib import Path

import pytest

# Add the scripts directory to sys.path so validate_prompts can be imported.
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import validate_prompts  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _write_prompt(tmp_path: Path, filename: str, content: str) -> Path:
    path = tmp_path / filename
    path.write_text(content, encoding="utf-8")
    return path


VALID_PROMPT_YML = """\
name: test-prompt
description: A test prompt
model: openai/gpt-4.1
messages:
  - role: system
    content: You are a helpful assistant.
  - role: user
    content: Hello, world!
"""


# ---------------------------------------------------------------------------
# iter_prompt_files
# ---------------------------------------------------------------------------


class TestIterPromptFiles:
    def test_finds_prompt_yml_files(self, tmp_path: Path) -> None:
        _write_prompt(tmp_path, "test.prompt.yml", VALID_PROMPT_YML)
        files = validate_prompts.iter_prompt_files(tmp_path)
        assert any(f.name == "test.prompt.yml" for f in files)

    def test_finds_prompt_yaml_files(self, tmp_path: Path) -> None:
        _write_prompt(tmp_path, "test.prompt.yaml", VALID_PROMPT_YML)
        files = validate_prompts.iter_prompt_files(tmp_path)
        assert any(f.name == "test.prompt.yaml" for f in files)

    def test_ignores_plain_yml_files(self, tmp_path: Path) -> None:
        _write_prompt(tmp_path, "config.yml", "key: value\n")
        files = validate_prompts.iter_prompt_files(tmp_path)
        assert not any(f.name == "config.yml" for f in files)

    def test_returns_empty_for_empty_directory(self, tmp_path: Path) -> None:
        assert validate_prompts.iter_prompt_files(tmp_path) == []

    def test_finds_files_in_subdirectories(self, tmp_path: Path) -> None:
        sub = tmp_path / "nested" / "dir"
        sub.mkdir(parents=True)
        _write_prompt(sub, "deep.prompt.yml", VALID_PROMPT_YML)
        files = validate_prompts.iter_prompt_files(tmp_path)
        assert any(f.name == "deep.prompt.yml" for f in files)

    def test_no_duplicates(self, tmp_path: Path) -> None:
        _write_prompt(tmp_path, "both.prompt.yml", VALID_PROMPT_YML)
        files = validate_prompts.iter_prompt_files(tmp_path)
        assert len(files) == len(set(files))

    def test_result_is_sorted(self, tmp_path: Path) -> None:
        for name in ("z.prompt.yml", "a.prompt.yml", "m.prompt.yml"):
            _write_prompt(tmp_path, name, VALID_PROMPT_YML)
        files = validate_prompts.iter_prompt_files(tmp_path)
        assert files == sorted(files)


# ---------------------------------------------------------------------------
# validate_prompt — happy path
# ---------------------------------------------------------------------------


class TestValidatePromptValid:
    def test_valid_prompt_returns_no_errors(self, tmp_path: Path) -> None:
        path = _write_prompt(tmp_path, "valid.prompt.yml", VALID_PROMPT_YML)
        assert validate_prompts.validate_prompt(path) == []

    def test_valid_prompt_with_assistant_role(self, tmp_path: Path) -> None:
        content = """\
name: chat
description: Chat prompt
model: openai/gpt-4.1
messages:
  - role: system
    content: System message.
  - role: user
    content: User message.
  - role: assistant
    content: Assistant reply.
"""
        path = _write_prompt(tmp_path, "chat.prompt.yml", content)
        assert validate_prompts.validate_prompt(path) == []

    def test_extra_fields_are_allowed(self, tmp_path: Path) -> None:
        content = VALID_PROMPT_YML + "extra_field: allowed\n"
        path = _write_prompt(tmp_path, "extra.prompt.yml", content)
        assert validate_prompts.validate_prompt(path) == []


# ---------------------------------------------------------------------------
# validate_prompt — invalid YAML
# ---------------------------------------------------------------------------


class TestValidatePromptInvalidYaml:
    def test_invalid_yaml_returns_error(self, tmp_path: Path) -> None:
        path = _write_prompt(tmp_path, "bad.prompt.yml", "key: [unclosed\n")
        errors = validate_prompts.validate_prompt(path)
        assert len(errors) == 1
        assert "invalid YAML" in errors[0]


# ---------------------------------------------------------------------------
# validate_prompt — not a mapping
# ---------------------------------------------------------------------------


class TestValidatePromptNotMapping:
    def test_list_at_top_level_returns_error(self, tmp_path: Path) -> None:
        path = _write_prompt(tmp_path, "list.prompt.yml", "- item1\n- item2\n")
        errors = validate_prompts.validate_prompt(path)
        assert any("must contain a YAML mapping" in e for e in errors)


# ---------------------------------------------------------------------------
# validate_prompt — missing required fields
# ---------------------------------------------------------------------------


class TestValidatePromptMissingFields:
    def test_missing_all_required_fields(self, tmp_path: Path) -> None:
        path = _write_prompt(tmp_path, "empty.prompt.yml", "extra: value\n")
        errors = validate_prompts.validate_prompt(path)
        error_text = " ".join(errors)
        for field in ("name", "description", "model", "messages"):
            assert field in error_text

    def test_missing_name_field(self, tmp_path: Path) -> None:
        content = """\
description: A prompt
model: openai/gpt-4.1
messages:
  - role: user
    content: Hello.
"""
        path = _write_prompt(tmp_path, "no_name.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("name" in e for e in errors)

    def test_missing_messages_field(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
"""
        path = _write_prompt(tmp_path, "no_messages.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("messages" in e for e in errors)


# ---------------------------------------------------------------------------
# validate_prompt — messages validation
# ---------------------------------------------------------------------------


class TestValidatePromptMessages:
    def test_empty_messages_list_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages: []
"""
        path = _write_prompt(tmp_path, "empty_msgs.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("non-empty list" in e for e in errors)

    def test_messages_not_a_list_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages: "not a list"
"""
        path = _write_prompt(tmp_path, "bad_msgs.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("non-empty list" in e for e in errors)

    def test_message_not_dict_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages:
  - just a string
"""
        path = _write_prompt(tmp_path, "str_msg.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("must be an object" in e for e in errors)

    def test_invalid_role_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages:
  - role: robot
    content: Hello.
"""
        path = _write_prompt(tmp_path, "bad_role.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("role must be" in e for e in errors)

    def test_empty_content_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages:
  - role: user
    content: "   "
"""
        path = _write_prompt(tmp_path, "empty_content.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("content must be non-empty" in e for e in errors)

    def test_missing_content_field_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages:
  - role: user
"""
        path = _write_prompt(tmp_path, "no_content.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("content must be non-empty" in e for e in errors)

    def test_missing_role_field_returns_error(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages:
  - content: Hello.
"""
        path = _write_prompt(tmp_path, "no_role.prompt.yml", content)
        errors = validate_prompts.validate_prompt(path)
        assert any("role must be" in e for e in errors)

    def test_multiple_messages_all_roles_valid(self, tmp_path: Path) -> None:
        content = """\
name: p
description: d
model: m
messages:
  - role: system
    content: System.
  - role: user
    content: User.
  - role: assistant
    content: Assistant.
"""
        path = _write_prompt(tmp_path, "all_roles.prompt.yml", content)
        assert validate_prompts.validate_prompt(path) == []
