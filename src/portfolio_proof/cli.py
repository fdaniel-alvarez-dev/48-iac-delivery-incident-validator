from __future__ import annotations

import argparse
import pathlib
import sys

from .engine import run_checks
from .reporting import render_markdown_report


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="portfolio_proof",
        description="IaC / delivery / incident validator (stdlib-only).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--examples",
        type=pathlib.Path,
        default=pathlib.Path("examples/good"),
        help="Path to an examples bundle (default: examples/good).",
    )

    report = sub.add_parser("report", parents=[common], help="Generate Markdown report.")
    report.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path("artifacts/report.md"),
        help="Output Markdown path (default: artifacts/report.md).",
    )

    sub.add_parser("validate", parents=[common], help="Exit non-zero on key-control failures.")

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    results = run_checks(args.examples)

    if args.command == "report":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(render_markdown_report(results), encoding="utf-8")
        return 0

    if args.command == "validate":
        return 1 if results.has_failures else 0

    raise RuntimeError(f"Unknown command: {args.command}")

