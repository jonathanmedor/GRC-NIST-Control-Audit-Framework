# GRC NIST Control Audit Framework

> **Status:** Scaffolded / In Planning

A structured compliance and assessment framework mapping baseline enterprise IT controls to **NIST CSF 2.0** and **CIS Critical Security Controls v8**, complete with audit checklists, quantitative risk scoring, and remediation workflows.

---

## Planned Capabilities

- **Control Crosswalk Engine:** Map enterprise baseline controls across NIST CSF 2.0 (Govern, Identify, Protect, Detect, Respond, Recover) and CIS Controls v8 Implementation Groups (IG1–IG3).
- **Evidence & Checklist Evaluation:** Assess control implementation maturity (`Not Implemented`, `Partial`, `Implemented`, `Verified`) from structured JSON/CSV assessment workbooks.
- **Quantitative Risk Scoring:** Calculate residual risk scores based on control gaps, asset criticality, and compensating controls.
- **Remediation & POA&M Generation:** Produce prioritized Plan of Action & Milestones (POA&M) workflows and audit-ready reports in **HTML, Markdown, CSV, and JSON**.

---

## Planned Project Structure

```text
GRC-NIST-Control-Audit-Framework/
├── data/                         # Synthetic control catalogs, crosswalks, and assessment inputs
├── docs/                         # Methodology, scoring rubrics, and audit checklists
├── src/nist_audit_framework/     # Core Python package (models, loaders, scoring, reporters, cli)
├── tests/                        # Unit tests (unittest)
├── output/                       # Generated compliance dashboards and POA&M reports
├── pyproject.toml                # Package metadata (Python 3.10+, zero-dependency stdlib)
└── LICENSE                       # MIT License
```

---

## Disclaimer

All control assessment workbooks, organizational profiles, and evidence records used in `data/` are 100% synthetic sample data created for demonstration and testing purposes.

---

## Author & Portfolio

Built by **Jonathan Médor** — [GitHub](https://github.com/jonathanmedor) | [LinkedIn](https://www.linkedin.com/in/jonathan-medor)
