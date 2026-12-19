# GRC NIST Control Audit Framework

<img width="1328" height="977" alt="GRC NIST Control Audit Framework" src="https://github.com/user-attachments/assets/da5dbab1-2aab-4e8e-b6ff-b922000d5554" />

---

A zero-dependency Python CLI compliance assessment, quantitative risk-scoring, and remediation workflow framework that maps baseline enterprise IT controls across **NIST CSF 2.0**, **CIS Critical Security Controls v8 (IG1–IG3)**, **NIST SP 800-53 Rev. 5**, and **ISO/IEC 27001:2022**.

Designed for Cybersecurity, GRC, and Internal Audit teams who need repeatable control readiness scoring, automated evidence-integrity checks, and prioritized **Plan of Action & Milestones (POA&M)** deliverables without relying on manual spreadsheet formulas.

---

## Key Capabilities

- **Multi-Framework Control Crosswalk:** 24 baseline enterprise controls spanning all six **NIST CSF 2.0** functions (`GV`, `ID`, `PR`, `DE`, `RS`, `RC`), mapped to **CIS v8** (`IG1`/`IG2`/`IG3`), **NIST SP 800-53**, and **ISO/IEC 27001:2022**.
- **CIS Implementation Group Scoping (`--ig-scope`):** Run targeted cyber-hygiene audits against `IG1`, mid-tier `IG2`, or full enterprise `IG3`/`ALL` baselines.
- **Automated Evidence Integrity Checks:**
  - **`Unverified Claim`:** Caps compliance credit at `50%` when a control claims `Implemented`/`Verified` without verifiable audit evidence.
  - **`Stale Evidence`:** Flags controls whose evidence exceeds `--evidence-max-age` (default: `180 days`) and enforces a residual risk floor until re-validated.
  - **`Compensating Control Applied`:** Applies a transparent 20% residual risk reduction when an approved compensating control is documented without masking the underlying gap.
- **Prioritized POA&M Engine:** Automatically generates `POAM-001..N` remediation tickets with risk-tiered SLAs (`Critical`: 30d, `High`: 60d, `Medium`: 90d, `Low`: 180d) and computed due dates.
- **Audit-Ready Multi-Format Deliverables:** Outputs a standalone interactive **HTML dashboard**, executive **Markdown report**, **CSV POA&M tracker**, and structured **JSON** payload.

---

## Project Structure

```text
GRC-NIST-Control-Audit-Framework/
├── data/
│   ├── control_catalog.json         # 24 baseline controls mapped to NIST CSF 2.0, CIS v8, 800-53, ISO 27001
│   └── enterprise_assessment.csv    # Synthetic enterprise assessment workbook
├── docs/
│   ├── METHODOLOGY.md               # Maturity model, residual risk formula, and SLA tier definitions
│   └── AUDIT_CHECKLIST.md           # Field audit checklist organized by NIST CSF 2.0 function
├── src/nist_audit_framework/
│   ├── models.py                    # Typed dataclasses for controls, assessments, scores, and POA&M items
│   ├── loaders.py                   # Validated JSON catalog & CSV assessment loaders
│   ├── engine.py                    # Compliance scoring, evidence checks, residual risk & POA&M engine
│   ├── reporters.py                 # HTML dashboard, Markdown, CSV POA&M, and JSON report writers
│   └── cli.py                       # Command-line interface
├── tests/
│   └── test_framework.py            # Unit tests covering scoring math, flags, IG scoping, and CLI outputs
├── output/                          # Generated sample audit deliverables
├── run_nist_audit.py                # Convenience root entry point
└── pyproject.toml                   # Package metadata (Python 3.10+, zero third-party dependencies)
```

---

## Quick Start

Requires **Python 3.10+** (standard library only — no third-party packages required).

### 1. Run the sample enterprise audit

```bash
python run_nist_audit.py --as-of 2026-12-08
```

### 2. Scope to CIS Implementation Group 1 (Essential Cyber Hygiene)

```bash
python run_nist_audit.py --as-of 2026-12-08 --ig-scope IG1 --output-dir output_ig1
```

### 3. Run with custom catalog, assessment, or evidence freshness policy

```bash
python run_nist_audit.py \
  --catalog path/to/control_catalog.json \
  --assessment path/to/enterprise_assessment.csv \
  --as-of 2026-12-08 \
  --evidence-max-age 90 \
  --formats html md csv json
```

### 4. Run the unit test suite

```bash
python -m unittest discover -s tests -v
```

---

## Generated Deliverables

- **`output/audit_dashboard.html`** — Standalone interactive executive dashboard with KPI cards, NIST CSF 2.0 function readiness bars, CIS IG summary cards, and live-filterable Control Matrix & POA&M tabs.
- **`output/audit_report.md`** — Executive Markdown report with framework rollups, prioritized POA&M table, and full control crosswalk register.
- **`output/poam_remediation.csv`** — Flat remediation tracker ready for Jira, ServiceNow, or Excel import.
- **`output/audit_results.json`** — Machine-readable JSON output for GRC/BI dashboards or automation pipelines.

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the complete scoring rubric and [docs/AUDIT_CHECKLIST.md](docs/AUDIT_CHECKLIST.md) for the auditor field checklist.

---

## Disclaimer

All control assessment observations, evidence references, and organizational roles in `data/` are 100% synthetic sample data created for demonstration and portfolio testing purposes.

---

## Author & Portfolio

Built by **Jonathan Médor** — explore more cybersecurity and GRC projects on [my GitHub profile](https://github.com/jonathanmedor) or connect on [LinkedIn](https://www.linkedin.com/in/jonathan-medor).
