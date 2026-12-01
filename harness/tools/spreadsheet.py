"""Spreadsheet inspection helpers for Excel/CSV engineering schedules."""

from pathlib import Path
from typing import Any


def inspect_workbook(xlsx_path: Path, max_rows: int = 40) -> dict[str, Any]:
    """Summarize sheets, headers, and sample rows from an Excel workbook."""
    import openpyxl

    wb = openpyxl.load_workbook(str(xlsx_path), data_only=False)
    summary: dict[str, Any] = {"sheets": {}}
    for name in wb.sheetnames:
        ws = wb[name]
        rows = []
        for r in ws.iter_rows(max_row=max_rows, values_only=True):
            if any(c is not None for c in r):
                rows.append(list(r))
        summary["sheets"][name] = {
            "max_row": ws.max_row,
            "max_column": ws.max_column,
            "sample_rows": rows[:15],
        }
    return summary
