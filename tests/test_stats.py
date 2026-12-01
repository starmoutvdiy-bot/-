"""Tests for textsift.stats."""

from textsift.stats import (
    TextStats,
    compute_readability,
    compute_stats,
    count_syllables,
    format_stats,
)


class TestComputeStats:
    def test_line_and_word_counts(self):
        lines = ["hello world", "foo bar baz"]
        stats = compute_stats(lines)
        assert stats.line_count == 2
        assert stats.word_count == 5

    def test_char_count(self):
        stats = compute_stats(["abc", "de"])
        assert stats.char_count == 5  # 3 + 2

    def test_unique_words(self):
        stats = compute_stats(["the cat sat", "the cat"])
        assert stats.unique_words == 3  # "the", "cat", "sat"

    def test_top_words_ordering(self):
        stats = compute_stats(["a a a b b c"], top_n=2)
        assert stats.top_words[0] == ("a", 3)
        assert stats.top_words[1] == ("b", 2)

    def test_empty_input(self):
        stats = compute_stats([])
        assert stats.line_count == 0
        assert stats.word_count == 0
        assert stats.char_count == 0


class TestFormatStats:
    def test_contains_all_fields(self):
        stats = TextStats(
            line_count=10,
            word_count=100,
            char_count=500,
            unique_words=40,
            top_words=[("the", 15), ("and", 10)],
        )
        output = format_stats(stats)
        assert "10" in output
        assert "100" in output
        assert "500" in output
        assert "40" in output
        assert "the" in output
        assert "15" in output

    def test_returns_string(self):
        stats = TextStats()
        assert isinstance(format_stats(stats), str)

    def test_comma_formatting_for_large_numbers(self):
        stats = TextStats(line_count=1000, word_count=20000, char_count=100000, unique_words=500)
        output = format_stats(stats)
        assert "1,000" in output
        assert "20,000" in output

    def test_empty_top_words(self):
        stats = TextStats(top_words=[])
        output = format_stats(stats)
        assert "Top words" in output  # label still present even if empty


class TestReadability:
    def test_count_syllables(self):
        assert count_syllables("cat") == 1
        assert count_syllables("table") == 2
        assert count_syllables("make") == 1
        assert count_syllables("banana") == 3

    def test_simple_text_is_easy(self):
        assert compute_readability(["The cat sat. The dog ran."]) > 90

    def test_complex_text_scores_lower(self):
        easy = compute_readability(["The cat sat on the mat."])
        hard = compute_readability(
            ["Institutional considerations necessitate comprehensive evaluation."]
        )
        assert hard < easy

    def test_empty_returns_zero(self):
        assert compute_readability([]) == 0.0


class TestPunctuationHandling:
    def test_punctuation_stripped(self):
        stats = compute_stats(["The mat. A mat, the MAT!"])
        assert dict(stats.top_words)["mat"] == 3
        assert "mat." not in dict(stats.top_words)

    def test_apostrophes_kept(self):
        stats = compute_stats(["don't stop"])
        assert dict(stats.top_words) == {"don't": 1, "stop": 1}

    def test_lone_punctuation_not_a_word(self):
        stats = compute_stats(["hello - world ..."])
        assert stats.word_count == 2
