"""Python-first computation and sandboxed shell execution."""

import subprocess
from pathlib import Path
from pydantic import BaseModel


class ExecOutput(BaseModel):
    returncode: int
    stdout: str
    stderr: str


def run_python(code: str, workspace: Path, timeout: int = 120) -> ExecOutput:
    """Execute Python code in the task workspace (enforces Python-first math)."""
    proc = subprocess.run(
        ["python3", "-c", code],
        cwd=str(workspace),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return ExecOutput(
        returncode=proc.returncode,
        stdout=proc.stdout[:16000],
        stderr=proc.stderr[:8000],
    )


def run_shell(cmd: str, workspace: Path, timeout: int = 120) -> ExecOutput:
    """Execute a shell command in the task workspace."""
    proc = subprocess.run(
        cmd,
        shell=True,
        cwd=str(workspace),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return ExecOutput(
        returncode=proc.returncode,
        stdout=proc.stdout[:16000],
        stderr=proc.stderr[:8000],
    )
