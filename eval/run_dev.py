"""Dev-set evaluation runner for the 29 public PLE tasks."""

import argparse
import json
from pathlib import Path

from harness import EngineeringHarness
from harness.config import HarnessConfig


def run_dev_suite(tasks_dir: Path, output_path: Path, model_api: str | None = None) -> None:
    cfg = HarnessConfig.from_yaml()
    if model_api:
        cfg.model_api = model_api

    results = []
    if tasks_dir.exists():
        for task_folder in sorted(tasks_dir.iterdir()):
            if not task_folder.is_dir():
                continue
            prompt_file = task_folder / "prompt.txt"
            prompt = prompt_file.read_text(encoding="utf-8") if prompt_file.exists() else task_folder.name
            agent = EngineeringHarness(config=cfg)
            res = agent.run_task(prompt=prompt, workspace=task_folder)
            res["task_id"] = task_folder.name
            results.append(res)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Evaluated {len(results)} tasks -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks-dir", type=Path, default=Path("data/dev/tasks"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/dev_results.json"))
    parser.add_argument("--model", type=str, default=None)
    args = parser.parse_args()
    run_dev_suite(args.tasks_dir, args.output, args.model)
