from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    title: str
    severity: str
    confidence: str
    path: str
    line: int
    end_line: int
    symbol: str
    rationale: str
    evidence: str
    review_hint: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ScanSummary:
    root: str
    files_seen: int
    files_analyzed: int
    files_skipped: int
    findings: tuple[Finding, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "root": self.root,
            "files_seen": self.files_seen,
            "files_analyzed": self.files_analyzed,
            "files_skipped": self.files_skipped,
            "finding_count": len(self.findings),
            "findings": [finding.to_dict() for finding in self.findings],
        }
