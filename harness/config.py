"""Configuration and cost/budget tracking for PLE Agent Harness."""

from pathlib import Path
from typing import Any
import yaml
from pydantic import BaseModel, Field


class HarnessConfig(BaseModel):
    model_api: str = "google-cloud/gemini-2.5-pro"
    max_steps: int = 60
    timeout_seconds: int = 21000
    max_cost_usd: float = 15.0
    discipline_routing: bool = True
    python_first_computation: bool = True
    context_compaction: bool = True
    deterministic_verification: bool = True

    @classmethod
    def from_yaml(cls, path: Path | str = "submission.yaml") -> "HarnessConfig":
        p = Path(path)
        if not p.exists():
            return cls()
        data: dict[str, Any] = yaml.safe_load(p.read_text()) or {}
        features = data.get("features", {})
        return cls(
            model_api=data.get("model_api", "google-cloud/gemini-2.5-pro"),
            max_steps=data.get("max_steps", 60),
            timeout_seconds=data.get("timeout_seconds", 21000),
            max_cost_usd=data.get("max_cost_usd", 15.0),
            discipline_routing=features.get("discipline_routing", True),
            python_first_computation=features.get("python_first_computation", True),
            context_compaction=features.get("context_compaction", True),
            deterministic_verification=features.get("deterministic_verification", True),
        )


class UsageTracker(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_cost_usd: float = 0.0
    steps_taken: int = 0

    def record(self, prompt_tok: int, comp_tok: int, cost_usd: float = 0.0) -> None:
        self.prompt_tokens += prompt_tok
        self.completion_tokens += comp_tok
        self.total_cost_usd += cost_usd
        self.steps_taken += 1
