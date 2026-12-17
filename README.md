# Code Compression Engine

A review-first tool for finding places where a codebase can become smaller or simpler without changing behavior.

The first release focuses on Python. It produces a Markdown report and structured JSON; it does not rewrite source files. Findings are review prompts, not claims of guaranteed savings.

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
code-compression scan ./path/to/project --output ./compression-report
```

The command writes `report.md` and `report.json` to the output directory.

## Initial checks

- Repeated function implementations, using normalized Python AST fingerprints.
- Long functions, as a prompt to consider splitting cohesive blocks.
- Branch-heavy functions, as a prompt to inspect control flow.

A matching AST is not proof that functions can safely be merged. Review call sites, decorators, scope, side effects, and intended ownership before acting.

## Principles

- **Read-only:** scans never modify source files.
- **Deterministic:** identical source and configuration produce the same findings.
- **Explainable:** every finding includes a rule ID, location, evidence, and review guidance.
- **Conservative:** generated and vendor directories are excluded by default.
- **Honest measurements:** no savings are claimed until a patch is applied and measured.

## Configuration

Create `.codecompression.toml` in the scanned repository:

```toml
[scanner]
include = ["*.py"]
exclude = [".git/**", ".venv/**", "build/**", "dist/**", "**/__pycache__/**"]
max_file_bytes = 1000000
long_function_lines = 60
branch_threshold = 8
```

## Current limitations

The first release parses Python syntax. It does not resolve imports across modules, prove code unreachable, infer runtime behavior, or estimate performance impact.

## Roadmap

1. Add language parser adapters.
2. Add finding review: accept, reject, defer, and annotate.
3. Generate patches only for explicitly approved findings.
4. Run project tests and static checks against each patch.
5. Create draft PRs with evidence and measured before/after results.
