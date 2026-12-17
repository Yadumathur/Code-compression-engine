import ast
from pathlib import Path

from code_compression.config import ScannerConfig
from code_compression.rules import SourceUnit, analyze
from code_compression.scanner import scan


def test_finds_matching_function_bodies(tmp_path: Path):
    source = """
def first(value):
    cleaned = value.strip()
    return cleaned.lower()

def second(value):
    cleaned = value.strip()
    return cleaned.lower()
"""
    findings = analyze(SourceUnit("sample.py", ast.parse(source)), ScannerConfig())
    duplicates = [item for item in findings if item.rule_id == "PY-DUP-001"]
    assert {item.symbol for item in duplicates} == {"first", "second"}


def test_long_function_threshold_can_be_changed(tmp_path: Path):
    body = "\n".join(f"    part_{index} = {index}" for index in range(8))
    (tmp_path / "sample.py").write_text(
        f"def work():\n{body}\n    return part_7\n", encoding="utf-8"
    )
    summary = scan(tmp_path, ScannerConfig(long_function_lines=5))
    assert any(item.rule_id == "PY-LEN-001" for item in summary.findings)


def test_invalid_python_is_skipped(tmp_path: Path):
    (tmp_path / "broken.py").write_text("def broken(:\n", encoding="utf-8")
    summary = scan(tmp_path)
    assert summary.files_analyzed == 0
    assert summary.files_skipped == 1
    assert summary.findings == ()


def test_scanning_does_not_modify_source(tmp_path: Path):
    path = tmp_path / "app.py"
    path.write_text("def greet(name):\n    return 'hello ' + name\n", encoding="utf-8")
    before = path.read_bytes()
    scan(tmp_path)
    assert path.read_bytes() == before
