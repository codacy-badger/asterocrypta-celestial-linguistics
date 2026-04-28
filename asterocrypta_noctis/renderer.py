"""Visible celestial conlang renderer.

This module creates decorative, explainable glyph text for art, UI, docs, and demos.
It is not a cryptographic security layer.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import random

GLYPH_FAMILIES = {
    "NEXUS": ["O", "OO", "(O)", "O|", "O/"],
    "DRIFT": [")", "(", "~)", "(~", "S"],
    "MASS": ["<>" , "<>", "[]", "<>|", "[[]]"],
    "FLARE": ["*", "+", "**", "*+", "+*"],
    "VEIL": ["-O-", "O-", "-O", "O=", "=O="],
}

SEMANTIC_CLOUDS = {
    "origin": ["thae-or", "first-return", "seed wound"],
    "hidden": ["vel-uun", "withheld motion", "eclipsed witness"],
    "boundary": ["keshal", "breathing edge", "living threshold"],
    "signal": ["tal-ith", "heat without fire", "carrier pulse"],
    "gate": ["esh-kor", "recurrence gate", "return aperture"],
    "silence": ["vaelum", "silent instruction", "unspoken vector"],
    "memory": ["orin-sae", "witnessed alignment", "echo archive"],
    "forgetting": ["nul-vehr", "permitted forgetting", "erased name"],
}

PHASE_MARKS = [".", ":", "::", "*", "'", "^"]
DENSITY_MARKS = ["", "~", "=", "#"]
ROTATIONS = [0, 45, 90, 135, 180, 225, 270, 315]


@dataclass(frozen=True)
class GlyphToken:
    family: str
    base: str
    phase_mark: str
    density_mark: str
    rotation: int
    semantic_cloud: str

    def render(self) -> str:
        return f"{self.base}{self.phase_mark}{self.density_mark}<r{self.rotation}:{self.family[:2]}>"


class AsterocryptaRenderer:
    """Deterministic art-language renderer."""

    def __init__(self, seed: str = "asterocrypta-local-demo") -> None:
        self.seed = seed

    def _rng(self, *parts: str) -> random.Random:
        digest = hashlib.sha256(("|".join([self.seed, *parts])).encode("utf-8")).digest()
        return random.Random(int.from_bytes(digest[:8], "big"))

    def tokenize(self, phrase: str, epoch: str = "E0") -> list[GlyphToken]:
        words = [w.strip(".,;:!?").lower() for w in phrase.split() if w.strip()]
        if not words:
            words = ["silence"]

        tokens: list[GlyphToken] = []
        semantic_keys = list(SEMANTIC_CLOUDS.keys())
        for index, word in enumerate(words):
            rng = self._rng(epoch, word, str(index))
            family = rng.choice(list(GLYPH_FAMILIES.keys()))
            semantic_key = semantic_keys[int(hashlib.sha256(word.encode()).hexdigest(), 16) % len(semantic_keys)]
            tokens.append(
                GlyphToken(
                    family=family,
                    base=rng.choice(GLYPH_FAMILIES[family]),
                    phase_mark=rng.choice(PHASE_MARKS),
                    density_mark=rng.choice(DENSITY_MARKS),
                    rotation=rng.choice(ROTATIONS),
                    semantic_cloud=rng.choice(SEMANTIC_CLOUDS[semantic_key]),
                )
            )
        return tokens

    def render_line(self, phrase: str, epoch: str = "E0") -> str:
        return "  ".join(token.render() for token in self.tokenize(phrase, epoch))

    def interpretive_cloud(self, phrase: str, epoch: str = "E0") -> list[str]:
        clouds = [token.semantic_cloud for token in self.tokenize(phrase, epoch)]
        return [
            " / ".join(clouds[:3]),
            " / ".join(reversed(clouds[-3:])),
            " -> ".join(clouds[::2]) if len(clouds) > 1 else clouds[0],
        ]

    def codex_page(self, phrase: str, epoch: str = "E0", width: int = 4) -> str:
        tokens = self.tokenize(phrase, epoch)
        header = f"ASTEROCYPTA NOCTIS :: epoch={epoch} :: visible symbolic layer"
        rows = [header, "-" * min(96, len(header) + 8)]
        for i in range(0, len(tokens), width):
            rows.append("   ".join(token.render() for token in tokens[i:i + width]))
        rows.append("-" * min(96, len(header) + 8))
        rows.append("Possible semantic clouds:")
        rows.extend(f" - {reading}" for reading in self.interpretive_cloud(phrase, epoch))
        return "\n".join(rows)
