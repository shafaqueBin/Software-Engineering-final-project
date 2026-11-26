"""Run unit tests with Python's built-in trace module and print a coverage summary."""

import ast
from pathlib import Path
import sys
import trace
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PACKAGE_DIR = ROOT / "uniclinic"


def executable_lines(py_file: Path) -> set[int]:
    """Return executable statement line numbers in a Python source file."""
    tree = ast.parse(py_file.read_text(encoding="utf-8"))
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt) and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # Skip module/function docstrings
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                continue
            lines.add(node.lineno)
    return lines


def main() -> int:
    tracer = trace.Trace(count=1, trace=0)

    def _run() -> unittest.TestResult:
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        return unittest.TextTestRunner(verbosity=1).run(suite)

    result = tracer.runfunc(_run)
    counts = tracer.results().counts

    executed_by_file: dict[Path, set[int]] = {}
    for (filename, lineno), count in counts.items():
        if count > 0:
            p = Path(filename).resolve()
            executed_by_file.setdefault(p, set()).add(lineno)

    print("\n=== UniClinic Coverage Summary ===")
    total_exec = 0
    total_hit = 0
    for py_file in sorted(PACKAGE_DIR.rglob("*.py")):
        resolved = py_file.resolve()
        exec_lines = executable_lines(resolved)
        if not exec_lines:
            continue
        hit_lines = exec_lines & executed_by_file.get(resolved, set())
        pct = (len(hit_lines) / len(exec_lines)) * 100.0
        total_exec += len(exec_lines)
        total_hit += len(hit_lines)
        rel = py_file.relative_to(ROOT).as_posix()
        print(f"{rel:<46} {len(hit_lines):>3}/{len(exec_lines):<3} ({pct:5.1f}%)")

    overall = (total_hit / total_exec * 100.0) if total_exec else 0.0
    print("-" * 62)
    print(f"{'TOTAL':<46} {total_hit:>3}/{total_exec:<3} ({overall:5.1f}%)")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
