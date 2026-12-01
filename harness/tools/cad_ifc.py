"""IFC4 / CAD inspection helpers."""

from pathlib import Path
from typing import Any


def inspect_ifc(ifc_path: Path) -> dict[str, Any]:
    """Summarize an IFC4 model's schema, storeys, and element counts."""
    try:
        import ifcopenshell  # type: ignore
    except ImportError:
        return {"error": "ifcopenshell not installed; install with `uv pip install ifcopenshell`"}

    model = ifcopenshell.open(str(ifc_path))
    storeys = [s.Name for s in model.by_type("IfcBuildingStorey")]
    products = model.by_type("IfcProduct")
    type_counts: dict[str, int] = {}
    for p in products:
        t = p.is_a()
        type_counts[t] = type_counts.get(t, 0) + 1

    return {
        "schema": model.schema,
        "storeys": storeys,
        "total_products": len(products),
        "type_counts": type_counts,
    }
