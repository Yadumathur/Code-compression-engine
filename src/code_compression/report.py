from __future__ import annotations

import json
from pathlib import Path

from .models import ScanSummary


def write_json(summary: ScanSummary, destination: Path) -> None:
    destination.write_text(
        json.dumps(summary.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def render_markdown(summary: ScanSummary) -> str:
    lines = [
        "# Code Compression Assessment",
        "",
        f"- **Repository:** `{summary.root}`",
        f"- **Files analyzed:** {summary.files_analyzed}",
        f"- **Files skipped:** {summary.files_skipped}",
        f"- **Findings:** {len(summary.findings)}",
        "",
        "> Findings are review prompts, not verified savings. The scan did not change source files.",
        "",
    ]
    if not summary.findings:
        lines.extend(["No findings matched the configured rules.", ""])
        return "\n".join(lines)

    lines.extend(["## Findings", ""])
    for number, finding in enumerate(summary.findings, 1):
        lines.extend([
            f"### {number}. {finding.title} — `{finding.rule_id}`",
            "",
            f"- **Location:** `{finding.path}:{finding.line}-{finding.end_line}`",
            f"- **Symbol:** `{finding.symbol}`",
            f"- **Severity / confidence:** {finding.severity} / {finding.confidence}",
            f"- **Evidence:** {finding.evidence}",
            f"- **Why review it:** {finding.rationale}",
            f"- **Review guidance:** {finding.review_hint}",
            "",
        ])
    lines.extend([
        "## Interpreting the results",
        "",
        "The scanner does not estimate lines or bytes saved because no transformation has been applied. "
        "A later optimization stage should record an explicit patch, run the repository tests, and measure "
        "the before/after result.",
        "",
    ])
    return "\n".join(lines)


def write_markdown(summary: ScanSummary, destination: Path) -> None:
    destination.write_text(render_markdown(summary), encoding="utf-8")
