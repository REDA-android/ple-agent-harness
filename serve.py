"""Entrypoint for PLE Competition Kit / Harbor container execution."""

import argparse
import json
from pathlib import Path

from harness import EngineeringHarness
from harness.config import HarnessConfig


def main() -> None:
    parser = argparse.ArgumentParser(description="PLE Agent Harness Entrypoint")
    parser.add_argument("--workspace", type=Path, default=Path("."))
    parser.add_argument("--prompt", type=str, default="")
    parser.add_argument("--config", type=Path, default=Path("submission.yaml"))
    args = parser.parse_args()

    cfg = HarnessConfig.from_yaml(args.config)
    agent = EngineeringHarness(config=cfg)
    result = agent.run_task(prompt=args.prompt, workspace=args.workspace)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
