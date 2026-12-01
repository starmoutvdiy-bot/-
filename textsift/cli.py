"""Command-line interface for textsift."""

from __future__ import annotations

import click

from textsift.filters import deduplicate_lines, filter_lines, slice_lines, transform_lines
from textsift.stats import compute_readability, compute_stats, format_stats


@click.group()
@click.version_option()
def main() -> None:
    """textsift - filter and summarize text from files or stdin."""


@main.command("filter")
@click.argument("file", type=click.File("r"), default="-")
@click.option("-p", "--pattern", required=True, help="Regex pattern to match.")
@click.option("-v", "--invert", is_flag=True, default=False, help="Invert match.")
@click.option("-i", "--ignore-case", is_flag=True, default=False)
def filter_cmd(file: click.File, pattern: str, invert: bool, ignore_case: bool) -> None:
    """Filter lines from FILE (or stdin) by PATTERN."""
    lines = file.readlines()
    stripped = [line.rstrip("\n") for line in lines]
    results = filter_lines(stripped, pattern, invert=invert, ignore_case=ignore_case)
    for line in results:
        click.echo(line)


@main.command("dedup")
@click.argument("file", type=click.File("r"), default="-")
@click.option("--no-preserve-order", is_flag=True, default=False)
def dedup_cmd(file: click.File, no_preserve_order: bool) -> None:
    """Remove duplicate lines from FILE (or stdin)."""
    lines = [line.rstrip("\n") for line in file.readlines()]
    results = deduplicate_lines(lines, preserve_order=not no_preserve_order)
    for line in results:
        click.echo(line)


@main.command("slice")
@click.argument("file", type=click.File("r"), default="-")
@click.option("--start", type=int, default=None, help="Start index (negative allowed).")
@click.option("--end", type=int, default=None, help="End index, exclusive (negative allowed).")
@click.option("--step", type=int, default=None, help="Step (negative reverses).")
def slice_cmd(file: click.File, start: int | None, end: int | None, step: int | None) -> None:
    """Print a slice of lines from FILE (or stdin), like Python list slicing."""
    lines = [line.rstrip("\n") for line in file.readlines()]
    try:
        results = slice_lines(lines, start, end, step)
    except ValueError as exc:
        raise click.BadParameter(str(exc), param_hint="--step") from exc
    for line in results:
        click.echo(line)


TRANSFORMS = {
    "strip": str.strip,
    "lower": str.lower,
    "upper": str.upper,
    "title": str.title,
    "squeeze": lambda s: " ".join(s.split()),
    "drop-empty": lambda s: s if s.strip() else None,
}


@main.command("transform")
@click.argument("file", type=click.File("r"), default="-")
@click.option(
    "-t",
    "--transform",
    "names",
    multiple=True,
    required=True,
    type=click.Choice(list(TRANSFORMS)),
    help="Transformation to apply; repeat to chain (applied in the order given).",
)
def transform_cmd(file: click.File, names: tuple[str, ...]) -> None:
    """Apply a chain of transformations to each line of FILE (or stdin).

    Example: textsift transform -t strip -t drop-empty -t upper notes.txt
    """
    lines = [line.rstrip("\n") for line in file.readlines()]
    for line in transform_lines(lines, [TRANSFORMS[n] for n in names]):
        click.echo(line)


@main.command("stats")
@click.argument("file", type=click.File("r"), default="-")
@click.option("--top-n", default=10, show_default=True, help="Number of top words.")
@click.option("--readability", is_flag=True, default=False, help="Include Flesch reading ease.")
def stats_cmd(file: click.File, top_n: int, readability: bool) -> None:
    """Print statistics for FILE (or stdin)."""
    lines = [line.rstrip("\n") for line in file.readlines()]
    stats = compute_stats(lines, top_n=top_n)
    click.echo(format_stats(stats))
    if readability:
        click.echo(f"Readability (Flesch): {compute_readability(lines):.1f}")
