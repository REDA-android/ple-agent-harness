# ple-agent-harness

Open-source autonomous agent harness for **Google - Agent Harness on Physical-Engineering's Last Exam (PLE)** (Apache-2.0).

## Architecture
- **Discipline Router (`harness/router.py`)**: Classifies tasks into Structural, Civil, Electrical, or Mechanical engineering and inventories workspace files (`.ifc`, `.pdf`, `.xlsx`, `.csv`).
- **Python-First Tooling (`harness/tools/`)**: Enforces Python-first computation (`shell_python.py`), IFC4/CAD inspection (`cad_ifc.py`), PDF drawing extraction (`pdf_drawing.py`), and Excel schedule inspection (`spreadsheet.py`).
- **Context Compactor (`harness/context.py`)**: Preserves pinned engineering constraints while compacting long-horizon tool histories.
- **Deterministic Verifier (`harness/verifier.py`)**: Validates deliverable existence, non-emptiness, and Python syntax before task completion.

## Quickstart
```bash
uv sync --extra dev
uv run pytest tests/
uv run python serve.py --workspace . --prompt "Check seismic shear wall"
```
