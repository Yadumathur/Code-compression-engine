from __future__ import annotations

import ast
from pathlib import Path

from .config import ScannerConfig
from .models import ScanSummary
from .rules import SourceUnit, analyze


def scan(root: Path, config: ScannerConfig | None = None) -> ScanSummary:
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Not a directory: {root}")
    config = config or ScannerConfig.load(root)

    candidates = sorted(path for path in root.rglob("*") if path.is_file())
    findings = []
    analyzed = skipped = 0

    for path in candidates:
        relative = path.relative_to(root).as_posix()
        if not config.accepts(relative):
            continue
        try:
            if path.stat().st_size > config.max_file_bytes:
                skipped += 1
                continue
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=relative)
        except (OSError, UnicodeDecodeError, SyntaxError):
            skipped += 1
            continue

        analyzed += 1
        findings.extend(analyze(SourceUnit(relative, tree), config))

    findings.sort(key=lambda item: (
        {"high": 0, "medium": 1, "low": 2}.get(item.severity, 3),
        item.path, item.line, item.rule_id, item.symbol,
    ))
    return ScanSummary(
        root=str(root),
        files_seen=len(candidates),
        files_analyzed=analyzed,
        files_skipped=skipped,
        findings=tuple(findings),
    )
