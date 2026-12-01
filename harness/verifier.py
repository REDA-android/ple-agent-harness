"""Deterministic verification loop for engineering deliverables."""

from pathlib import Path
from pydantic import BaseModel


class VerificationResult(BaseModel):
    passed: bool
    checks_run: list[str]
    failures: list[str]


def verify_workspace(workspace: Path, expected_files: list[str] | None = None) -> VerificationResult:
    """Run deterministic checks on generated engineering deliverables."""
    checks_run: list[str] = []
    failures: list[str] = []

    if expected_files:
        checks_run.append("expected_files_exist")
        for rel in expected_files:
            p = workspace / rel
            if not p.exists() or p.stat().st_size == 0:
                failures.append(f"Missing or empty deliverable: {rel}")

    # Check Python scripts syntax if any were generated
    py_files = list(workspace.rglob("*.py")) if workspace.exists() else []
    if py_files:
        checks_run.append("python_syntax_check")
        for pyf in py_files:
            if any(part.startswith(".") for part in pyf.parts):
                continue
            try:
                compile(pyf.read_text(encoding="utf-8"), str(pyf), "exec")
            except SyntaxError as exc:
                failures.append(f"SyntaxError in {pyf.name}: {exc}")

    return VerificationResult(
        passed=len(failures) == 0,
        checks_run=checks_run,
        failures=failures,
    )
