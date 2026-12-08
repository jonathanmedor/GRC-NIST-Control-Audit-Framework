# Compliance Scoring & Risk Assessment Methodology

This document defines the scoring model, evidence verification rules, quantitative residual risk calculation, and remediation SLA tiers used by **GRC-NIST-Control-Audit-Framework**.

---

## 1. Framework Alignment

Every baseline control in `data/control_catalog.json` is mapped to four industry standards:

- **NIST Cybersecurity Framework (CSF) 2.0:** Organized across all six core functions — **Govern (`GV`)**, **Identify (`ID`)**, **Protect (`PR`)**, **Detect (`DE`)**, **Respond (`RS`)**, and **Recover (`RC`)**.
- **CIS Critical Security Controls v8:** Mapped to specific Safeguards and **Implementation Groups (`IG1`, `IG2`, `IG3`)** to support phased cyber-hygiene scoping via `--ig-scope`.
- **NIST SP 800-53 Rev. 5:** Cross-referenced control identifiers for federal/enterprise audit alignment.
- **ISO/IEC 27001:2022:** Annex A control references for ISMS readiness.

---

## 2. Maturity Scale & Compliance Credit

Each assessed control is scored on a 0–4 implementation maturity scale:

| Maturity Level | Status Label | Compliance Credit | Interpretation |
| ---: | --- | ---: | --- |
| `0` | `Not Implemented` | `0.00` (0%) | Control does not exist or is non-functional. |
| `1` | `Ad Hoc` | `0.25` (25%) | Informal or reactive execution; undocumented. |
| `2` | `Partial` | `0.50` (50%) | Documented and deployed in part of the environment; coverage gaps remain. |
| `3` | `Implemented` | `0.85` (85%) | Deployed enterprise-wide and managed; minor automation or verification gaps. |
| `4` | `Verified` | `1.00` (100%) | Fully implemented, continuously monitored, and independently evidenced. |

---

## 3. Evidence Verification & Freshness Controls

To prevent "checkbox compliance," the engine applies two automated audit-integrity checks:

1. **Unverified Claim Cap:** If a control claims `Implemented` (3) or `Verified` (4) without both `evidence_provided=true` and a non-empty `evidence_ref`, its effective compliance credit is capped at **`0.50`** and it is flagged as **`Unverified Claim`**.
2. **Stale Evidence Detection:** If `last_reviewed` exceeds `--evidence-max-age` (default: `180 days`) for any control at maturity >= 2, it is flagged as **`Stale Evidence`** and receives a minimum residual risk floor of **25% of inherent risk** until re-validated.

---

## 4. Quantitative Residual Risk Formula

1. **Inherent Risk (4–100 scale):**
   $$\text{Inherent Risk} = \text{Impact}_{1..5} \times \text{Likelihood}_{1..5} \times 4$$
2. **Base Residual Risk:**
   $$\text{Residual Risk} = \text{Inherent Risk} \times (1 - \text{Effective Credit})$$
3. **Compensating Control Adjustment:** If a documented `compensating_control` is present while a gap exists, residual risk is multiplied by `0.80` (20% mitigation credit) and flagged as **`Compensating Control Applied`** so leadership sees both the mitigation and the underlying gap.

---

## 5. Risk Tiers & POA&M Remediation SLAs

All controls with `Residual Risk > 0` automatically generate prioritized **Plan of Action & Milestones (POA&M)** items sorted by Risk Tier and descending Residual Risk:

| Risk Tier | Residual Risk Range | Remediation SLA | Expected Governance Action |
| --- | --- | ---: | --- |
| **Critical** | `65.0 – 100.0` | `30 days` | Immediate executive visibility, emergency remediation or formal risk acceptance. |
| **High** | `40.0 – 64.9` | `60 days` | Prioritized engineering sprint item with bi-weekly GRC tracking. |
| **Medium** | `20.0 – 39.9` | `90 days` | Scheduled quarterly remediation milestone. |
| **Low** | `0.1 – 19.9` | `180 days` | Standard maintenance backlog or evidence refresh cycle. |
| **Compliant** | `0.0` | `N/A` | No remediation required; retain evidence for next audit cycle. |
