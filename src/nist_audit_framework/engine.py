"""Core NIST CSF 2.0 / CIS v8 compliance scoring, risk engine, and POA&M generator."""

from __future__ import annotations

from datetime import date, timedelta

from .models import (
    AssessmentRecord,
    AuditSummary,
    CSF_FUNCTION_NAMES,
    ControlDefinition,
    EvaluatedControl,
    FunctionScore,
    PoamItem,
    VALID_CSF_FUNCTIONS,
    VALID_STATUSES,
)

# Compliance credit earned per maturity level (0..4)
MATURITY_CREDIT: dict[int, float] = {
    0: 0.00,  # Not Implemented
    1: 0.25,  # Ad Hoc
    2: 0.50,  # Partial
    3: 0.85,  # Implemented
    4: 1.00,  # Verified
}

# Compensating controls mitigate 20% of residual risk without hiding the primary gap
COMPENSATING_CONTROL_FACTOR = 0.80

# Evidence ceiling when a control claims Implemented/Verified without audit evidence
UNVERIFIED_CREDIT_CAP = 0.50

# Risk tier thresholds and remediation SLA windows (in days)
RISK_TIER_SLA: dict[str, int] = {
    "Critical": 30,
    "High": 60,
    "Medium": 90,
    "Low": 180,
    "Compliant": 0,
}

IG_SCOPE_MAP: dict[str, set[str]] = {
    "IG1": {"IG1"},
    "IG2": {"IG1", "IG2"},
    "IG3": {"IG1", "IG2", "IG3"},
    "ALL": {"IG1", "IG2", "IG3"},
}

TIER_ORDER: dict[str, int] = {
    "Critical": 0,
    "High": 1,
    "Medium": 2,
    "Low": 3,
    "Compliant": 4,
}


def classify_risk_tier(residual_risk: float) -> str:
    """Map a 0-100 residual risk score to a qualitative risk tier."""
    if residual_risk <= 0.0:
        return "Compliant"
    if residual_risk >= 65.0:
        return "Critical"
    if residual_risk >= 40.0:
        return "High"
    if residual_risk >= 20.0:
        return "Medium"
    return "Low"


def evaluate_control(
    control: ControlDefinition,
    assessment: AssessmentRecord | None,
    as_of_date: date,
    evidence_max_age_days: int = 180,
) -> EvaluatedControl:
    """Evaluate a single control's compliance credit, flags, and residual risk."""
    flags: list[str] = []

    if assessment is None:
        assessment = AssessmentRecord(
            control_id=control.control_id,
            status="Not Implemented",
            maturity_level=0,
            evidence_provided=False,
            evidence_ref="",
            last_reviewed=None,
            owner="Unassigned",
            notes="Control missing from assessment workbook; defaulted to Not Implemented.",
        )
        flags.append("Missing Assessment")

    base_credit = MATURITY_CREDIT[assessment.maturity_level]
    effective_credit = base_credit

    # Evidence verification check for Implemented / Verified claims
    if assessment.maturity_level >= 3 and (
        not assessment.evidence_provided or not assessment.evidence_ref
    ):
        flags.append("Unverified Claim")
        effective_credit = min(effective_credit, UNVERIFIED_CREDIT_CAP)

    # Evidence freshness check
    days_since_review: int | None = None
    if assessment.last_reviewed is not None:
        days_since_review = (as_of_date - assessment.last_reviewed).days
        if days_since_review > evidence_max_age_days and assessment.maturity_level >= 2:
            flags.append("Stale Evidence")

    inherent_risk = control.inherent_risk_score
    gap_factor = 1.0 - effective_credit
    residual_risk = inherent_risk * gap_factor

    # Compensating control mitigation credit (applies when a gap exists)
    if assessment.compensating_control and residual_risk > 0.0:
        flags.append("Compensating Control Applied")
        residual_risk *= COMPENSATING_CONTROL_FACTOR

    # Stale evidence floor ensures outdated sign-offs trigger re-validation
    if "Stale Evidence" in flags:
        stale_floor = inherent_risk * 0.25
        if residual_risk < stale_floor:
            residual_risk = stale_floor

    residual_risk = round(residual_risk, 1)
    risk_tier = classify_risk_tier(residual_risk)

    return EvaluatedControl(
        control=control,
        assessment=assessment,
        effective_credit=round(effective_credit, 2),
        inherent_risk=inherent_risk,
        residual_risk=residual_risk,
        risk_tier=risk_tier,
        flags=flags,
        days_since_review=days_since_review,
    )


def _build_poam_items(
    evaluated: list[EvaluatedControl],
    as_of_date: date,
) -> list[PoamItem]:
    """Generate prioritized POA&M remediation items for all non-compliant controls."""
    non_compliant = [item for item in evaluated if item.risk_tier != "Compliant"]
    non_compliant.sort(
        key=lambda x: (
            TIER_ORDER[x.risk_tier],
            -x.residual_risk,
            x.control.control_id,
        )
    )

    poam_items: list[PoamItem] = []
    for idx, item in enumerate(non_compliant, start=1):
        sla_days = RISK_TIER_SLA[item.risk_tier]
        due_date = (as_of_date + timedelta(days=sla_days)).isoformat()

        gap_parts: list[str] = [
            f"Status: {item.assessment.status} (Maturity {item.assessment.maturity_level}/4)"
        ]
        if "Unverified Claim" in item.flags:
            gap_parts.append("Evidence missing for claimed implementation")
        if "Stale Evidence" in item.flags and item.days_since_review is not None:
            gap_parts.append(f"Last reviewed {item.days_since_review} days ago")
        if "Missing Assessment" in item.flags:
            gap_parts.append("No assessment record submitted")

        action = item.control.remediation_guidance
        if "Unverified Claim" in item.flags:
            action = (
                f"Upload verifiable audit evidence ({item.control.audit_criteria}) "
                f"and confirm control effectiveness."
            )
        elif "Stale Evidence" in item.flags and item.assessment.maturity_level >= 3:
            action = (
                f"Re-validate control and refresh audit evidence "
                f"({item.control.audit_criteria})."
            )

        poam_items.append(
            PoamItem(
                poam_id=f"POAM-{idx:03d}",
                control_id=item.control.control_id,
                control_title=item.control.title,
                nist_csf_subcategory=item.control.nist_csf_subcategory,
                cis_control=item.control.cis_control,
                cis_ig=item.control.cis_ig,
                risk_tier=item.risk_tier,
                residual_risk=item.residual_risk,
                current_status=item.assessment.status,
                owner=item.assessment.owner,
                gap_summary="; ".join(gap_parts),
                recommended_action=action,
                sla_days=sla_days,
                due_date=due_date,
                flags=list(item.flags),
            )
        )

    return poam_items


def run_assessment(
    catalog: list[ControlDefinition],
    assessments: dict[str, AssessmentRecord],
    as_of_date: date,
    ig_scope: str = "ALL",
    evidence_max_age_days: int = 180,
) -> tuple[AuditSummary, list[EvaluatedControl], list[PoamItem]]:
    """Execute a full NIST CSF 2.0 & CIS v8 compliance audit and risk scoring run."""
    scope_key = ig_scope.upper()
    if scope_key not in IG_SCOPE_MAP:
        raise ValueError(
            f"Invalid ig_scope '{ig_scope}'. Expected one of {tuple(IG_SCOPE_MAP)}."
        )

    allowed_igs = IG_SCOPE_MAP[scope_key]
    scoped_controls = [c for c in catalog if c.cis_ig in allowed_igs]

    evaluated = [
        evaluate_control(
            control=ctrl,
            assessment=assessments.get(ctrl.control_id),
            as_of_date=as_of_date,
            evidence_max_age_days=evidence_max_age_days,
        )
        for ctrl in scoped_controls
    ]

    poam_items = _build_poam_items(evaluated, as_of_date=as_of_date)

    total = len(evaluated)
    if total == 0:
        overall_compliance = 0.0
        avg_maturity = 0.0
        avg_inherent = 0.0
        avg_residual = 0.0
        risk_reduction = 0.0
    else:
        overall_compliance = round(
            (sum(e.effective_credit for e in evaluated) / total) * 100.0, 1
        )
        avg_maturity = round(
            sum(e.assessment.maturity_level for e in evaluated) / total, 2
        )
        avg_inherent = round(sum(e.inherent_risk for e in evaluated) / total, 1)
        avg_residual = round(sum(e.residual_risk for e in evaluated) / total, 1)
        risk_reduction = (
            round(((avg_inherent - avg_residual) / avg_inherent) * 100.0, 1)
            if avg_inherent > 0
            else 0.0
        )

    by_risk_tier: dict[str, int] = {
        tier: 0 for tier in ("Critical", "High", "Medium", "Low", "Compliant")
    }
    by_status: dict[str, int] = {status: 0 for status in VALID_STATUSES}
    for e in evaluated:
        by_risk_tier[e.risk_tier] += 1
        by_status[e.assessment.status] += 1

    # Roll up by NIST CSF 2.0 Function
    by_function: list[FunctionScore] = []
    for fn_code in VALID_CSF_FUNCTIONS:
        fn_items = [e for e in evaluated if e.control.nist_csf_function == fn_code]
        if not fn_items:
            continue
        fn_count = len(fn_items)
        fn_compliant = sum(1 for e in fn_items if e.risk_tier == "Compliant")
        fn_comp_pct = round(
            (sum(e.effective_credit for e in fn_items) / fn_count) * 100.0, 1
        )
        fn_maturity = round(
            sum(e.assessment.maturity_level for e in fn_items) / fn_count, 2
        )
        fn_residual = round(sum(e.residual_risk for e in fn_items) / fn_count, 1)
        by_function.append(
            FunctionScore(
                function_code=fn_code,
                function_name=CSF_FUNCTION_NAMES[fn_code],
                control_count=fn_count,
                compliant_count=fn_compliant,
                compliance_pct=fn_comp_pct,
                avg_maturity=fn_maturity,
                avg_residual_risk=fn_residual,
            )
        )

    # Roll up by CIS Implementation Group
    by_cis_ig: dict[str, dict[str, float | int]] = {}
    for ig in ("IG1", "IG2", "IG3"):
        ig_items = [e for e in evaluated if e.control.cis_ig == ig]
        if not ig_items:
            continue
        ig_count = len(ig_items)
        by_cis_ig[ig] = {
            "control_count": ig_count,
            "compliance_pct": round(
                (sum(e.effective_credit for e in ig_items) / ig_count) * 100.0, 1
            ),
            "avg_residual_risk": round(
                sum(e.residual_risk for e in ig_items) / ig_count, 1
            ),
        }

    summary = AuditSummary(
        as_of_date=as_of_date.isoformat(),
        ig_scope=scope_key,
        evidence_max_age_days=evidence_max_age_days,
        total_controls=total,
        overall_compliance_pct=overall_compliance,
        avg_maturity=avg_maturity,
        avg_inherent_risk=avg_inherent,
        avg_residual_risk=avg_residual,
        risk_reduction_pct=risk_reduction,
        open_poam_count=len(poam_items),
        by_risk_tier=by_risk_tier,
        by_status=by_status,
        by_function=by_function,
        by_cis_ig=by_cis_ig,
    )

    return summary, evaluated, poam_items
