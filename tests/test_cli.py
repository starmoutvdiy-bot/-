"""Tests for the textsift CLI."""

from click.testing import CliRunner

from textsift.cli import main


def run(args, text):
    return CliRunner().invoke(main, args, input=text)


def test_filter():
    result = run(["filter", "-p", "foo"], "foo\nbar\nfood\n")
    assert result.exit_code == 0
    assert result.output == "foo\nfood\n"


def test_dedup():
    result = run(["dedup"], "a\nb\na\n")
    assert result.output == "a\nb\n"


def test_slice_negative():
    result = run(["slice", "--start", "-2"], "1\n2\n3\n4\n")
    assert result.output == "3\n4\n"


def test_slice_zero_step_errors():
    result = run(["slice", "--step", "0"], "1\n2\n")
    assert result.exit_code != 0
    assert "step" in result.output


def test_stats_readability():
    result = run(["stats", "--readability"], "The cat sat.\n")
    assert result.exit_code == 0
    assert "Readability (Flesch):" in result.output
