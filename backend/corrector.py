"""
backend/corrector.py
Post-processing corrections for common Whisper errors on Filipino/Philippine English speech.
Add entries as you discover consistent mis-transcriptions during testing.
"""

import re

# ── Correction dictionary ─────────────────────────────────
# Format: "wrong whisper output" -> "correct word/phrase"
# Keys are lowercased for matching; replacement preserves your casing.

CORRECTIONS = {
    "di ba":            "diba",
    "puwede":           "pwede",
    "ganon":            "ganun",
    "ganoon":           "ganun",
    "palengkin":        "palengke",
    "aray":             "aral",
    "nahiwan":          "naiwan",
    "guru":             "guro",
    "mandaling":        "madaling",
    "tumuktog":         "tumugtog",
    "sampagita":        "sampaguita",

    "the lecture is over.":     "",
    "the lecture is over":      "",
    "thank you for watching.":  "",
    "thank you for watching":   "",
    "if you want to learn english": "",
}

# ── Sentence-level fixes (regex) ──────────────────────────
# Applied after word corrections.

REGEX_FIXES = [
    (re.compile(r'\b(\w+)( \1){3,}\b', re.IGNORECASE), r'\1'),
    (re.compile(r'((?:\w+ ){2,6})(?:\1){2,}', re.IGNORECASE), r'\1'),
    (re.compile(r'\b\w{20,}\b'), ''),
    (re.compile(r'  +'), ' '),
    (re.compile(r'^\s+|\s+$'), ''),
]


class Corrector:
    def __init__(self, custom_corrections: dict | None = None):
        self._corrections = {**CORRECTIONS}
        if custom_corrections:
            self._corrections.update(custom_corrections)

        # Build a single regex for all word corrections (word-boundary aware)
        pattern = r'\b(' + '|'.join(
            re.escape(k) for k in sorted(self._corrections, key=len, reverse=True)
        ) + r')\b'
        self._word_re = re.compile(pattern, re.IGNORECASE)

    def correct(self, text: str) -> str:
        if not text:
            return text

        # Word-level corrections
        def replace_word(m):
            return self._corrections.get(m.group(0).lower(), m.group(0))

        text = self._word_re.sub(replace_word, text)

        # Regex-level fixes
        for pattern, replacement in REGEX_FIXES:
            text = pattern.sub(replacement, text)

        return text.strip()

    def add_correction(self, wrong: str, right: str):
        """Add a correction at runtime (e.g. from user feedback in Streamlit)."""
        self._corrections[wrong.lower()] = right
        # Rebuild the regex
        pattern = r'\b(' + '|'.join(
            re.escape(k) for k in sorted(self._corrections, key=len, reverse=True)
        ) + r')\b'
        self._word_re = re.compile(pattern, re.IGNORECASE)
