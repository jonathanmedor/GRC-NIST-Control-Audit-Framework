"""Data loaders and validators for control catalogs (JSON) and assessments (CSV)."""

from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path

from .models import (
    AssessmentRecord,
    ControlDefinition,
    VALID_CIS_IGS,
    VALID_CSF_FUNCTIONS,
    VALID_STATUSES,
)


def _parse_bool(raw: str) -> bool:
    return raw.strip().lower() in {"true", "yes", "1", "y"}


def _parse_optional_date(raw: str) -> date | None:
    cleaned = raw.strip()
    if not cleaned:
        return None
    return date.fromisoformat(cleaned)


def load_control_catalog(path: Path) -> list[ControlDefinition]:
    """Load and validate baseline control definitions from a JSON catalog."""
    raw_items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_items, list) or not raw_items:
        raise ValueError(f"Control catalog at {path} must be a non-empty JSON list.")

    controls: list[ControlDefinition] = []
    seen_ids: set[str] = set()

    for entry in raw_items:
        cid = str(entry["control_id"]).strip()
        if cid in seen_ids:
            raise ValueError(f"Duplicate control_id '{cid}' in control catalog.")
        seen_ids.add(cid)

        fn_code = str(entry["nist_csf_function"]).strip().upper()
        if fn_code not in VALID_CSF_FUNCTIONS:
            raise ValueError(
                f"Control '{cid}' has invalid nist_csf_function '{fn_code}'. "
                f"Expected one of {VALID_CSF_FUNCTIONS}."
            )

        cis_ig = str(entry["cis_ig"]).strip().upper()
        if cis_ig not in VALID_CIS_IGS:
            raise ValueError(
                f"Control '{cid}' has invalid cis_ig '{cis_ig}'. "
                f"Expected one of {VALID_CIS_IGS}."
            )

        impact = int(entry["inherent_impact"])
        likelihood = int(entry["inherent_likelihood"])
        if not (1 <= impact <= 5 and 1 <= likelihood <= 5):
            raise ValueError(
                f"Control '{cid}' inherent impact ({impact}) and likelihood "
                f"({likelihood}) must both be between 1 and 5."
            )

        controls.append(
            ControlDefinition(
                control_id=cid,
                title=str(entry["title"]).strip(),
                nist_csf_function=fn_code,
                nist_csf_function_name=str(entry["nist_csf_function_name"]).strip(),
                nist_csf_subcategory=str(entry["nist_csf_subcategory"]).strip(),
                cis_control=str(entry["cis_control"]).strip(),
                cis_ig=cis_ig,
                nist_800_53=[str(x).strip() for x in entry.get("nist_800_53", [])],
                iso_27001=[str(x).strip() for x in entry.get("iso_27001", [])],
                inherent_impact=impact,
                inherent_likelihood=likelihood,
                audit_criteria=str(entry["audit_criteria"]).strip(),
                remediation_guidance=str(entry["remediation_guidance"]).strip(),
            )
        )

    return controls


def load_assessment_workbook(path: Path) -> dict[str, AssessmentRecord]:
    """Load enterprise control assessment observations from a CSV workbook."""
    records: dict[str, AssessmentRecord] = {}

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row_num, row in enumerate(reader, start=2):
            cid = (row.get("control_id") or "").strip()
            if not cid:
                continue

            status = (row.get("status") or "").strip()
            if status not in VALID_STATUSES:
                raise ValueError(
                    f"Row {row_num} ({cid}) has invalid status '{status}'. "
                    f"Expected one of {VALID_STATUSES}."
                )

            maturity = int((row.get("maturity_level") or "0").strip())
            if not (0 <= maturity <= 4):
                raise ValueError(
                    f"Row {row_num} ({cid}) maturity_level ({maturity}) must be 0..4."
                )

            records[cid] = AssessmentRecord(
                control_id=cid,
                status=status,
                maturity_level=maturity,
                evidence_provided=_parse_bool(row.get("evidence_provided") or ""),
                evidence_ref=(row.get("evidence_ref") or "").strip(),
                last_reviewed=_parse_optional_date(row.get("last_reviewed") or ""),
                owner=(row.get("owner") or "Unassigned").strip() or "Unassigned",
                compensating_control=(row.get("compensating_control") or "").strip(),
                notes=(row.get("notes") or "").strip(),
            )

    return records
