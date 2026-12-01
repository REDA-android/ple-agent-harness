"""Discipline router and deliverable extractor for PLE tasks."""

from enum import Enum
from pathlib import Path
from pydantic import BaseModel


class Discipline(str, Enum):
    STRUCTURAL = "structural"
    CIVIL = "civil"
    ELECTRICAL = "electrical"
    MECHANICAL = "mechanical"
    GENERAL = "general"


DISCIPLINE_KEYWORDS: dict[Discipline, list[str]] = {
    Discipline.STRUCTURAL: [
        "seismic", "shear wall", "beam", "column", "rebar", "concrete",
        "steel", "truss", "moment frame", "asce 7", "aci 318", "aisc", "ifc",
    ],
    Discipline.CIVIL: [
        "footing", "settlement", "soil", "clay", "foundation", "grading",
        "stormwater", "drainage", "retaining wall", "geotechnical", "culvert",
    ],
    Discipline.ELECTRICAL: [
        "circuit", "breaker", "panelboard", "transformer", "voltage drop",
        "ampacity", "nec", "short circuit", "load calculation", "conduit", "lighting",
    ],
    Discipline.MECHANICAL: [
        "hvac", "chilled water", "cooling tower", "duct", "piping", "ashrae",
        "thermodynamics", "pump", "sprinkler", "airflow", "cfm", "btu",
    ],
}


class TaskProfile(BaseModel):
    discipline: Discipline
    workspace_files: list[str]
    has_ifc: bool = False
    has_pdf: bool = False
    has_spreadsheet: bool = False


def route_task(prompt: str, workspace: Path) -> TaskProfile:
    """Classify engineering discipline and inventory workspace file types."""
    text = prompt.lower()
    scores: dict[Discipline, int] = {d: 0 for d in Discipline if d != Discipline.GENERAL}
    for disc, keywords in DISCIPLINE_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                scores[disc] += 1

    best_disc = max(scores, key=lambda d: scores[d])
    if scores[best_disc] == 0:
        best_disc = Discipline.GENERAL

    files: list[str] = []
    has_ifc = False
    has_pdf = False
    has_spreadsheet = False

    if workspace.exists():
        for p in sorted(workspace.rglob("*")):
            if p.is_file() and not any(part.startswith(".") for part in p.parts):
                rel = str(p.relative_to(workspace))
                files.append(rel)
                suf = p.suffix.lower()
                if suf == ".ifc":
                    has_ifc = True
                elif suf == ".pdf":
                    has_pdf = True
                elif suf in {".xlsx", ".xls", ".csv"}:
                    has_spreadsheet = True

    return TaskProfile(
        discipline=best_disc,
        workspace_files=files,
        has_ifc=has_ifc,
        has_pdf=has_pdf,
        has_spreadsheet=has_spreadsheet,
    )
