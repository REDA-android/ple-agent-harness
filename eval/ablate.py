"""Cross-model ablation runner for Stage 1 Writeup comparison table."""

import argparse
from pathlib import Path
from eval.run_dev import run_dev_suite


DEFAULT_MODELS = [
    "google-cloud/gemini-2.5-pro",
    "google-cloud/gemini-2.5-flash",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks-dir", type=Path, default=Path("data/dev/tasks"))
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    args = parser.parse_args()

    for model in args.models:
        slug = model.replace("/", "_")
        out = Path("artifacts") / f"ablation_{slug}.json"
        run_dev_suite(args.tasks_dir, out, model_api=model)


if __name__ == "__main__":
    main()
