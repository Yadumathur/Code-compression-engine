from __future__ import annotations

import fnmatch
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ScannerConfig:
    include: tuple[str, ...] = ("*.py",)
    exclude: tuple[str, ...] = (
        ".git/**", ".venv/**", "build/**", "dist/**",
        "**/__pycache__/**", "**/site-packages/**", "**/node_modules/**",
    )
    max_file_bytes: int = 1_000_000
    long_function_lines: int = 60
    branch_threshold: int = 8

    @classmethod
    def load(cls, root: Path) -> "ScannerConfig":
        path = root / ".codecompression.toml"
        if not path.exists():
            return cls()
        with path.open("rb") as handle:
            values = tomllib.load(handle).get("scanner", {})
        defaults = cls()
        return cls(
            include=tuple(values.get("include", defaults.include)),
            exclude=tuple(values.get("exclude", defaults.exclude)),
            max_file_bytes=int(values.get("max_file_bytes", defaults.max_file_bytes)),
            long_function_lines=int(values.get("long_function_lines", defaults.long_function_lines)),
            branch_threshold=int(values.get("branch_threshold", defaults.branch_threshold)),
        )

    def accepts(self, relative_path: str) -> bool:
        included = any(fnmatch.fnmatch(relative_path, pattern) for pattern in self.include)
        excluded = any(fnmatch.fnmatch(relative_path, pattern) for pattern in self.exclude)
        return included and not excluded
