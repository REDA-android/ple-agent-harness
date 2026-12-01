"""Core Plan -> Execute -> Verify -> Refine agent loop for PLE."""

from pathlib import Path
from typing import Any, Callable

from harness.config import HarnessConfig, UsageTracker
from harness.context import ContextManager
from harness.router import route_task
from harness.verifier import verify_workspace


class EngineeringHarness:
    """Autonomous engineering agent harness."""

    def __init__(
        self,
        config: HarnessConfig | None = None,
        llm_fn: Callable[[list[dict[str, str]], str], str] | None = None,
    ) -> None:
        self.config = config or HarnessConfig.from_yaml()
        self.llm_fn = llm_fn
        self.context = ContextManager()
        self.tracker = UsageTracker()

    def run_task(
        self,
        prompt: str,
        workspace: Path,
        expected_files: list[str] | None = None,
    ) -> dict[str, Any]:
        profile = route_task(prompt, workspace)
        self.context.pin_fact(f"Discipline: {profile.discipline.value}")
        self.context.pin_fact(f"Workspace files: {len(profile.workspace_files)}")

        messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": (
                    f"You are a licensed {profile.discipline.value} engineering agent. "
                    "Always execute calculations in Python (never mental math) and verify deliverables."
                ),
            },
            {"role": "user", "content": prompt},
        ]

        last_response = ""
        for step in range(self.config.max_steps):
            if self.tracker.total_cost_usd >= self.config.max_cost_usd:
                break

            if self.config.context_compaction:
                messages = self.context.compact(messages)

            if self.llm_fn is None:
                last_response = f"[Dry-run step {step + 1}] Routed to {profile.discipline.value}."
                break

            last_response = self.llm_fn(messages, self.config.model_api)
            messages.append({"role": "assistant", "content": last_response})
            self.tracker.record(prompt_tok=0, comp_tok=0, cost_usd=0.0)

            if "FINAL_DELIVERABLE_READY" in last_response:
                if self.config.deterministic_verification:
                    ver = verify_workspace(workspace, expected_files=expected_files)
                    if ver.passed:
                        break
                    messages.append(
                        {
                            "role": "user",
                            "content": f"Verification failed: {ver.failures}. Please fix and retry.",
                        }
                    )
                else:
                    break

        verification = verify_workspace(workspace, expected_files=expected_files)
        return {
            "discipline": profile.discipline.value,
            "steps": self.tracker.steps_taken,
            "verification": verification.model_dump(),
            "last_response": last_response,
        }
