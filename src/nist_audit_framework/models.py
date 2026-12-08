"""Typed data models for the GRC NIST Control Audit Framework."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date


VALID_CSF_FUNCTIONS: tuple[str, ...] = ("GV", "ID", "PR", "DE", "RS", "RC")
CSF_FUNCTION_NAMES: dict[str, str] = {
    "GV": "Govern",
    "ID": "Identify",
    "PR": "Protect",
    "DE": "Detect",
    "RS": "Respond",
    "RC": "Recover",
}
VALID_CIS_IGS: tuple[str, ...] = ("IG1", "IG2", "IG3")
VALID_STATUSES: tuple[str, ...] = (
    "Not Implemented",
    "Ad Hoc",
    "Partial",
    "Implemented",
    "Verified",
)


@dataclass(frozen=True)
class ControlDefinition:
    """Baseline enterprise security control mapped across frameworks."""

    control_id: str
    title: str
    nist_csf_function: str
    nist_csf_function_name: str
    nist_csf_subcategory: str
    cis_control: str
    cis_ig: str
    nist_800_53: list[str]
    iso_27001: list[str]
    inherent_impact: int
    inherent_likelihood: int
    audit_criteria: str
    remediation_guidance: str

    @property
    def inherent_risk_score(self) -> float:
        """Return inherent risk score on a 4-100 scale (impact * likelihood * 4)."""
        return round(float(self.inherent_impact * self.inherent_likelihood * 4), 1)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["inherent_risk_score"] = self.inherent_risk_score
        return data


@dataclass(frozen=True)
class AssessmentRecord:
    """Observed implementation state for a single control during an audit."""

    control_id: str
    status: str
    maturity_level: int
    evidence_provided: bool
    evidence_ref: str
    last_reviewed: date | None
    owner: str
    compensating_control: str = ""
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "control_id": self.control_id,
            "status": self.status,
            "maturity_level": self.maturity_level,
            "evidence_provided": self.evidence_provided,
            "evidence_ref": self.evidence_ref,
            "last_reviewed": self.last_reviewed.isoformat() if self.last_reviewed else None,
            "owner": self.owner,
            "compensating_control": self.compensating_control,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class EvaluatedControl:
    """Scored result combining a baseline ControlDefinition with its AssessmentRecord."""

    control: ControlDefinition
    assessment: AssessmentRecord
    effective_credit: float
    inherent_risk: float
    residual_risk: float
    risk_tier: str
    flags: list[str] = field(default_factory=list)
    days_since_review: int | None = None

    def to_dict(self) -> dict:
        return {
            "control_id": self.control.control_id,
            "title": self.control.title,
            "nist_csf_function": self.control.nist_csf_function,
            "nist_csf_function_name": self.control.nist_csf_function_name,
            "nist_csf_subcategory": self.control.nist_csf_subcategory,
            "cis_control": self.control.cis_control,
            "cis_ig": self.control.cis_ig,
            "nist_800_53": self.control.nist_800_53,
            "iso_27001": self.control.iso_27001,
            "status": self.assessment.status,
            "maturity_level": self.assessment.maturity_level,
            "evidence_provided": self.assessment.evidence_provided,
            "evidence_ref": self.assessment.evidence_ref,
            "last_reviewed": (
                self.assessment.last_reviewed.isoformat()
                if self.assessment.last_reviewed
                else None
            ),
            "days_since_review": self.days_since_review,
            "owner": self.assessment.owner,
            "compensating_control": self.assessment.compensating_control,
            "notes": self.assessment.notes,
            "effective_credit": self.effective_credit,
            "inherent_risk": self.inherent_risk,
            "residual_risk": self.residual_risk,
            "risk_tier": self.risk_tier,
            "flags": self.flags,
        }


@dataclass(frozen=True)
class PoamItem:
    """Prioritized Plan of Action & Milestones (POA&M) remediation item."""

    poam_id: str
    control_id: str
    control_title: str
    nist_csf_subcategory: str
    cis_control: str
    cis_ig: str
    risk_tier: str
    residual_risk: float
    current_status: str
    owner: str
    gap_summary: str
    recommended_action: str
    sla_days: int
    due_date: str
    flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class FunctionScore:
    """Aggregated compliance and risk metrics for a NIST CSF 2.0 Function."""

    function_code: str
    function_name: str
    control_count: int
    compliant_count: int
    compliance_pct: float
    avg_maturity: float
    avg_residual_risk: float

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class AuditSummary:
    """Top-level executive metrics for a completed NIST CSF / CIS audit run."""

    as_of_date: str
    ig_scope: str
    evidence_max_age_days: int
    total_controls: int
    overall_compliance_pct: float
    avg_maturity: float
    avg_inherent_risk: float
    avg_residual_risk: float
    risk_reduction_pct: float
    open_poam_count: int
    by_risk_tier: dict[str, int]
    by_status: dict[str, int]
    by_function: list[FunctionScore]
    by_cis_ig: dict[str, dict[str, float | int]]

    def to_dict(self) -> dict:
        return {
            "as_of_date": self.as_of_date,
            "ig_scope": self.ig_scope,
            "evidence_max_age_days": self.evidence_max_age_days,
            "total_controls": self.total_controls,
            "overall_compliance_pct": self.overall_compliance_pct,
            "avg_maturity": self.avg_maturity,
            "avg_inherent_risk": self.avg_inherent_risk,
            "avg_residual_risk": self.avg_residual_risk,
            "risk_reduction_pct": self.risk_reduction_pct,
            "open_poam_count": self.open_poam_count,
            "by_risk_tier": self.by_risk_tier,
            "by_status": self.by_status,
            "by_function": [fn.to_dict() for fn in self.by_function],
            "by_cis_ig": self.by_cis_ig,
        }
