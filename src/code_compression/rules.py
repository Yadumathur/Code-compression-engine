from __future__ import annotations

import ast
import hashlib
from collections import defaultdict
from dataclasses import dataclass

from .models import Finding


@dataclass(frozen=True, slots=True)
class SourceUnit:
    relative_path: str
    tree: ast.Module


def _functions(tree: ast.AST) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    return [
        node for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def _end_line(node: ast.AST) -> int:
    return int(getattr(node, "end_lineno", getattr(node, "lineno", 1)))


def _fingerprint(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    # Ignore function names and decorators for body matching. Decorators still
    # matter to runtime behavior and are called out in the review guidance.
    normalized_node = ast.FunctionDef(
        name="_function",
        args=node.args,
        body=node.body,
        decorator_list=[],
        returns=node.returns,
        type_comment=node.type_comment,
    )
    if isinstance(node, ast.AsyncFunctionDef):
        normalized_node = ast.AsyncFunctionDef(
            name="_function",
            args=node.args,
            body=node.body,
            decorator_list=[],
            returns=node.returns,
            type_comment=node.type_comment,
        )
    normalized = ast.dump(normalized_node, annotate_fields=True, include_attributes=False)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _branch_count(node: ast.AST) -> int:
    branch_types = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.ExceptHandler)
    return sum(isinstance(child, branch_types) for child in ast.walk(node))


def analyze(unit: SourceUnit, config) -> list[Finding]:
    findings: list[Finding] = []
    functions = _functions(unit.tree)
    duplicate_groups: dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]] = defaultdict(list)

    for node in functions:
        if _end_line(node) - node.lineno >= 3:
            duplicate_groups[_fingerprint(node)].append(node)

    for fingerprint, matches in duplicate_groups.items():
        if len(matches) < 2:
            continue
        names = ", ".join(sorted(node.name for node in matches))
        for node in matches:
            findings.append(Finding(
                rule_id="PY-DUP-001",
                title="Repeated function implementation",
                severity="medium",
                confidence="medium",
                path=unit.relative_path,
                line=node.lineno,
                end_line=_end_line(node),
                symbol=node.name,
                rationale="Another function in this file has the same normalized syntax tree. Shared logic may be easier to maintain in one place.",
                evidence=f"Matching functions: {names}. AST fingerprint: {fingerprint[:12]}.",
                review_hint="Compare call sites, decorators, side effects, and ownership before extracting shared logic.",
            ))

    for node in functions:
        line_count = _end_line(node) - node.lineno + 1
        if line_count >= config.long_function_lines:
            findings.append(Finding(
                rule_id="PY-LEN-001",
                title="Long function",
                severity="low",
                confidence="high",
                path=unit.relative_path,
                line=node.lineno,
                end_line=_end_line(node),
                symbol=node.name,
                rationale="The function spans many lines. A cohesive block may be easier to understand as a small helper.",
                evidence=f"{line_count} source lines; configured threshold is {config.long_function_lines}.",
                review_hint="Extract only blocks with clear inputs and outputs; avoid trivial wrapper functions.",
            ))

        branches = _branch_count(node)
        if branches >= config.branch_threshold:
            findings.append(Finding(
                rule_id="PY-CFG-001",
                title="Branch-heavy function",
                severity="medium",
                confidence="high",
                path=unit.relative_path,
                line=node.lineno,
                end_line=_end_line(node),
                symbol=node.name,
                rationale="The function contains many control-flow constructs. Guard clauses or separating independent cases may make it easier to follow.",
                evidence=f"{branches} branch constructs; configured threshold is {config.branch_threshold}.",
                review_hint="Check whether branches represent distinct rules. Preserve ordering and exception behavior.",
            ))
    return findings
