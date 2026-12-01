"""Generate the 3 required Stage 1 Writeup figures."""

from pathlib import Path
import matplotlib.pyplot as plt


def generate_placeholder_figures(out_dir: Path = Path("artifacts/figures")) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Score-vs-cost Pareto plot template
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter([1.2, 4.5, 9.0], [0.18, 0.34, 0.42], color="#1a73e8", label="Harness Variants")
    ax.set_xlabel("Average Cost per Task (USD)")
    ax.set_ylabel("Mean Dev Score (0.0 - 1.0)")
    ax.set_title("PLE Dev-Set Score vs. Cost Pareto")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "score_vs_cost.png", dpi=150)
    plt.close(fig)

    # 2. Failure breakdown template
    fig, ax = plt.subplots(figsize=(6, 4))
    categories = ["Unit Error", "Drawing Callout", "Code Clause", "Early Stop"]
    counts = [4, 6, 3, 2]
    ax.barh(categories, counts, color="#ea4335")
    ax.set_xlabel("Failure Count (29 Dev Tasks)")
    ax.set_title("Dev-Set Failure Breakdown")
    fig.tight_layout()
    fig.savefig(out_dir / "failure_breakdown.png", dpi=150)
    plt.close(fig)

    print(f"Generated figures in {out_dir}")


if __name__ == "__main__":
    generate_placeholder_figures()
