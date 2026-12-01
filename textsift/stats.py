"""Text statistics and summarization functions for textsift."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field


# A word is a run of letters/digits, optionally joined by apostrophes
# (so "don't" stays one word). Surrounding punctuation is ignored.
_TOKEN = re.compile(r"\w+(?:['’]\w+)*")


@dataclass
class TextStats:
    """Aggregate statistics for a body of text."""

    line_count: int = 0
    word_count: int = 0
    char_count: int = 0
    unique_words: int = 0
    top_words: list[tuple[str, int]] = field(default_factory=list)


def compute_stats(lines: list[str], *, top_n: int = 10) -> TextStats:
    """Compute aggregate statistics over a list of text lines.

    Args:
        lines: Input lines of text.
        top_n: How many of the most frequent words to include.

    Words are case-insensitive and stripped of surrounding punctuation,
    so "Mat." and "mat" count as the same word.

    Returns:
        A populated TextStats instance.
    """
    word_counter: Counter[str] = Counter()

    for line in lines:
        word_counter.update(_TOKEN.findall(line.lower()))

    return TextStats(
        line_count=len(lines),
        word_count=sum(word_counter.values()),
        char_count=sum(len(line) for line in lines),
        unique_words=len(word_counter),
        top_words=word_counter.most_common(top_n),
    )


def format_stats(stats: TextStats) -> str:
    """Return a human-readable summary of a TextStats object.

    Args:
        stats: A populated TextStats instance.

    Returns:
        A multi-line formatted string with right-aligned, comma-separated counts
        and a top-words list in the form word(count), ...
    """
    top = ", ".join(f"{word}({count:,})" for word, count in stats.top_words)
    return (
        f"Lines  : {stats.line_count:>9,}\n"
        f"Words  : {stats.word_count:>9,}\n"
        f"Chars  : {stats.char_count:>9,}\n"
        f"Unique : {stats.unique_words:>9,}\n"
        f"Top words: {top}"
    )


_VOWEL_GROUPS = re.compile(r"[aeiouy]+")
_WORD = re.compile(r"[A-Za-z]+")
_SENTENCE_END = re.compile(r"[.!?]+")


def count_syllables(word: str) -> int:
    """Estimate syllables in a word by counting vowel groups (heuristic)."""
    word = word.lower()
    count = len(_VOWEL_GROUPS.findall(word))
    if word.endswith("e") and not word.endswith("le") and count > 1:
        count -= 1  # silent trailing "e"
    return max(count, 1)


def compute_readability(lines: list[str]) -> float:
    """Return the Flesch reading ease score for the text.

    Formula (Flesch, 1948)::

        206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)

    Higher scores mean easier text (90-100: very easy, 0-30: very hard).
    Syllables are estimated with a vowel-group heuristic. Text with no
    terminal punctuation counts as one sentence. Returns 0.0 for text
    without words.
    """
    text = " ".join(lines)
    words = _WORD.findall(text)
    if not words:
        return 0.0
    sentences = max(len(_SENTENCE_END.findall(text)), 1)
    syllables = sum(count_syllables(w) for w in words)
    return 206.835 - 1.015 * (len(words) / sentences) - 84.6 * (syllables / len(words))
