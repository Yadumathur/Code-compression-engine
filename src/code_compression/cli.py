from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .report import write_json, write_markdown
from .scanner import scan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="code-compression",
        description="Find reviewable code reduction and simplification opportunities.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("scan", help="Analyze a source tree without modifying it.")
    scan_parser.add_argument("root", type=Path)
    scan_parser.add_argument("--output", type=Path, default=Path(".compression-report"))
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command != "scan":
        return 2
    try:
        summary = scan(args.root)
    except (NotADirectoryError, PermissionError) as error:
        print(str(error), file=sys.stderr)
        return 2

    args.output.mkdir(parents=True, exist_ok=True)
    write_markdown(summary, args.output / "report.md")
    write_json(summary, args.output / "report.json")
    print(
        f"Analyzed {summary.files_analyzed} files; {len(summary.findings)} findings. "
        f"Reports written to {args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
