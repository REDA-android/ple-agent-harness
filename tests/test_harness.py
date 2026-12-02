"""Unit and integration tests for ple-agent-harness."""

from pathlib import Path
from harness import EngineeringHarness
from harness.config import HarnessConfig
from harness.context import ContextManager
from harness.router import Discipline, route_task
from harness.tools.shell_python import run_python
from harness.verifier import verify_workspace


def test_discipline_routing(tmp_path: Path) -> None:
    (tmp_path / "model.ifc").write_text("ISO-10303-21;")
    profile = route_task("Design seismic shear wall per ACI 318", tmp_path)
    assert profile.discipline == Discipline.STRUCTURAL
    assert profile.has_ifc is True


def test_python_first_tool(tmp_path: Path) -> None:
    out = run_python("print(21 * 2)", tmp_path)
    assert out.returncode == 0
    assert out.stdout.strip() == "42"


def test_context_compaction() -> None:
    cm = ContextManager(max_history_chars=100, head_keep=1, tail_keep=2)
    cm.pin_fact("Unit: kN/m^2")
    msgs = [{"role": "user", "content": "x" * 40} for _ in range(10)]
    compacted = cm.compact(msgs)
    assert len(compacted) == 4
    assert "Unit: kN/m^2" in compacted[1]["content"]


def test_verifier_catches_missing_and_syntax_error(tmp_path: Path) -> None:
    (tmp_path / "bad.py").write_text("def broken(:\n")
    res = verify_workspace(tmp_path, expected_files=["report.md"])
    assert res.passed is False
    assert len(res.failures) == 2


def test_harness_dry_run(tmp_path: Path) -> None:
    cfg = HarnessConfig.from_yaml("submission.yaml")
    agent = EngineeringHarness(config=cfg)
    res = agent.run_task("Calculate chilled water pump head in HVAC loop", tmp_path)
    assert res["discipline"] == "mechanical"
    assert res["verification"]["passed"] is True


def test_plot_figures(tmp_path: Path) -> None:
    from eval.plot_figures import generate_placeholder_figures

    generate_placeholder_figures(tmp_path)
    assert (tmp_path / "score_vs_cost.png").exists()
    assert (tmp_path / "failure_breakdown.png").exists()


def test_run_dev_suite_empty(tmp_path: Path) -> None:
    from eval.run_dev import run_dev_suite

    out = tmp_path / "results.json"
    run_dev_suite(tmp_path / "nonexistent_tasks", out)
    assert out.exists()
    assert out.read_text().strip() == "[]"
