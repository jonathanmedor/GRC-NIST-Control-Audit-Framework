# NIST CSF 2.0 & CIS Controls v8 Compliance Audit Report

- **Assessment Date:** `2026-12-08`
- **CIS Scope:** `ALL`
- **Evidence Freshness Policy:** `<= 180 days`
- **Controls Assessed:** `24`
- **Overall Compliance Score:** `60.2%`
- **Average Maturity:** `2.33 / 4.00`
- **Average Inherent Risk:** `61.0` -> **Residual Risk:** `23.2` (`62.0%` risk reduction)
- **Open POA&M Items:** `20`

## NIST CSF 2.0 Function Readiness

| Function | Controls | Compliant | Compliance % | Avg Maturity | Avg Residual Risk |
| --- | ---: | ---: | ---: | ---: | ---: |
| **GV** — Govern | 4 | 1 | 58.8% | 2.25 | 29.4 |
| **ID** — Identify | 4 | 0 | 61.3% | 2.25 | 23.4 |
| **PR** — Protect | 4 | 1 | 62.5% | 2.75 | 21.9 |
| **DE** — Detect | 4 | 1 | 65.0% | 2.50 | 18.8 |
| **RS** — Respond | 4 | 0 | 55.0% | 2.00 | 21.4 |
| **RC** — Recover | 4 | 1 | 58.8% | 2.25 | 24.4 |

## CIS Controls v8 Implementation Group Summary

| Implementation Group | Controls | Compliance % | Avg Residual Risk |
| --- | ---: | ---: | ---: |
| **IG1** | 10 | 73.0% | 16.7 |
| **IG2** | 11 | 50.5% | 30.5 |
| **IG3** | 3 | 53.3% | 18.2 |

## Risk Tier Distribution

| Risk Tier | Count |
| --- | ---: |
| Critical | 1 |
| High | 3 |
| Medium | 9 |
| Low | 7 |
| Compliant | 4 |

## Prioritized POA&M Remediation Plan

| POA&M ID | Control | NIST CSF | CIS v8 | Risk Tier | Residual Risk | Owner | Due Date | Recommended Action |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| `POAM-001` | `CTL-GV-04` Third-Party & Supply Chain Risk Management | `GV.SC-06` | `CIS 15.2` (IG2) | **Critical** | 80.0 | Procurement & GRC | `2027-01-07` | Implement a formal TPRM workflow requiring annual security questionnaires, SOC 2 reviews, and breach notification SLAs for Tier-1 vendors. |
| `POAM-002` | `CTL-RC-02` Periodic Backup Restoration Testing | `RC.RP-04` | `CIS 11.5` (IG1) | **High** | 64.0 | Infrastructure | `2027-02-06` | Schedule and document quarterly bare-metal/VM and database restore tests verifying RTO and RPO compliance. |
| `POAM-003` | `CTL-ID-03` Data Classification & Sensitive Data Mapping | `ID.AM-07` | `CIS 3.1` (IG1) | **High** | 48.0 | Data Governance | `2027-02-06` | Publish a 4-tier data classification standard and inventory all repositories storing Restricted or Confidential data. |
| `POAM-004` | `CTL-RS-02` Annual Incident Response Tabletop Exercises | `RS.MA-04` | `CIS 17.7` (IG2) | **High** | 48.0 | Incident Response | `2027-02-06` | Conduct an annual cross-functional IR tabletop exercise and track resulting improvement actions to closure. |
| `POAM-005` | `CTL-DE-03` SIEM Correlation Rules & Anomaly Alerting | `DE.AE-02` | `CIS 8.11` (IG2) | **Medium** | 32.0 | SecOps | `2027-03-08` | Deploy version-controlled SIEM detection rules mapped to MITRE ATT&CK and establish daily alert triage SLAs. |
| `POAM-006` | `CTL-GV-02` Enterprise Risk Management & Risk Register | `GV.RM-01` | `CIS 17.1` (IG2) | **Medium** | 32.0 | GRC Team | `2027-03-08` | Establish a centralized risk register with standardized impact/likelihood scoring and quarterly risk committee reviews. |
| `POAM-007` | `CTL-PR-02` Least Privilege & Periodic User Access Reviews | `PR.AA-05` | `CIS 6.8` (IG2) | **Medium** | 32.0 | IAM & GRC | `2027-03-08` | Automate quarterly HR-to-IAM access reconciliation and enforce 24-hour termination revocation SLAs. |
| `POAM-008` | `CTL-PR-03` Encryption at Rest & in Transit | `PR.DS-01` | `CIS 3.10` (IG2) | **Medium** | 30.0 | Cloud Engineering | `2027-03-08` | Upload verifiable audit evidence (Verify TLS 1.2+ for all external/internal sensitive traffic and AES-256 disk/database encryption with managed KMS keys.) and confirm control effectiveness. |
| `POAM-009` | `CTL-RC-03` Disaster Recovery Plan (DRP) & Failover Validation | `RC.RP-01` | `CIS 11.1` (IG2) | **Medium** | 30.0 | Infrastructure | `2027-03-08` | Update the enterprise DRP with current dependencies and conduct an annual Tier-1 failover exercise. |
| `POAM-010` | `CTL-DE-04` Continuous Threat Intelligence & Detection Tuning | `DE.AE-06` | `CIS 13.7` (IG3) | **Medium** | 27.0 | Threat Intel / SecOps | `2027-03-08` | Integrate curated IOC feeds into SIEM/EDR and run quarterly detection validation tests against high-priority ATT&CK techniques. |
| `POAM-011` | `CTL-PR-04` Network Segmentation & Baseline Hardening | `PR.IR-01` | `CIS 12.2` (IG2) | **Medium** | 25.6 | Network Engineering | `2027-03-08` | Enforce default-deny inter-VLAN ACLs, isolate management interfaces, and apply CIS configuration baselines via GPO/Ansible. |
| `POAM-012` | `CTL-ID-02` Authorized Software & SaaS Inventory | `ID.AM-02` | `CIS 2.1` (IG1) | **Medium** | 24.0 | IT Operations | `2027-03-08` | Maintain an approved software catalog and schedule monthly EDR/MDM audits to flag unauthorized or EOL software. |
| `POAM-013` | `CTL-RS-03` Automated Containment & Account Isolation | `RS.MI-01` | `CIS 17.6` (IG3) | **Medium** | 24.0 | SecOps | `2027-03-08` | Implement and test rapid host-isolation and identity session-revocation playbooks across EDR and IdP platforms. |
| `POAM-014` | `CTL-DE-01` Centralized Audit Log Collection & Retention | `DE.CM-01` | `CIS 8.2` (IG1) | **Low** | 16.0 | SecOps | `2027-06-06` | Re-validate control and refresh audit evidence (Verify Syslog, Windows Security, firewall, and cloud audit logs forward to a central SIEM with >= 90 days hot / 1 year cold retention.). |
| `POAM-015` | `CTL-ID-04` Continuous Vulnerability Scanning & Prioritization | `ID.RA-01` | `CIS 7.5` (IG2) | **Low** | 12.0 | SecOps | `2027-06-06` | Enable authenticated weekly vulnerability scans across all subnets and enforce 14-day Critical / 30-day High remediation SLAs. |
| `POAM-016` | `CTL-ID-01` Enterprise Hardware Asset Inventory | `ID.AM-01` | `CIS 1.1` (IG1) | **Low** | 9.6 | IT Infrastructure | `2027-06-06` | Deploy automated asset discovery integrated with MDM/DHCP/cloud APIs and reconcile unmanaged devices weekly. |
| `POAM-017` | `CTL-RS-01` Incident Response Plan & Runbooks | `RS.MA-01` | `CIS 17.4` (IG2) | **Low** | 9.0 | Incident Response | `2027-06-06` | Maintain an executive-approved IRP with step-by-step containment playbooks and out-of-band communication contacts. |
| `POAM-018` | `CTL-GV-03` Cybersecurity Roles, Responsibilities & Authorities | `GV.RR-02` | `CIS 17.2` (IG1) | **Low** | 5.4 | IT Governance | `2027-06-06` | Document and communicate a formal RACI matrix assigning control ownership and incident escalation authority. |
| `POAM-019` | `CTL-RS-04` Post-Incident Lessons Learned & Regulatory Reporting | `RS.CO-02` | `CIS 17.8` (IG2) | **Low** | 4.8 | Legal & GRC | `2027-06-06` | Formalize mandatory post-incident review templates and legal notification decision trees for all Sev-1/Sev-2 incidents. |
| `POAM-020` | `CTL-RC-04` Recovery Communication & Crisis Continuity | `RC.CO-03` | `CIS 17.5` (IG3) | **Low** | 3.6 | Corporate Comms | `2027-06-06` | Create pre-approved crisis communication templates and an out-of-band status notification channel. |

## Full Control Assessment Matrix

| Control ID | Title | NIST CSF | CIS v8 | NIST 800-53 | ISO 27001 | Status | Maturity | Residual Risk | Tier | Flags |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `CTL-GV-01` | Cybersecurity Governance Policy & Charter | `GV.OC-01` | `CIS 14.1` (IG1) | PM-1, PL-1 | A.5.1 | Verified | 4/4 | 0.0 | **Compliant** | — |
| `CTL-GV-02` | Enterprise Risk Management & Risk Register | `GV.RM-01` | `CIS 17.1` (IG2) | RA-1, PM-9 | A.5.2 | Partial | 2/4 | 32.0 | **Medium** | — |
| `CTL-GV-03` | Cybersecurity Roles, Responsibilities & Authorities | `GV.RR-02` | `CIS 17.2` (IG1) | PM-2, PS-2 | A.5.2, A.5.3 | Implemented | 3/4 | 5.4 | **Low** | — |
| `CTL-GV-04` | Third-Party & Supply Chain Risk Management | `GV.SC-06` | `CIS 15.2` (IG2) | SR-2, SA-9 | A.5.19, A.5.20 | Not Implemented | 0/4 | 80.0 | **Critical** | — |
| `CTL-ID-01` | Enterprise Hardware Asset Inventory | `ID.AM-01` | `CIS 1.1` (IG1) | CM-8 | A.5.9 | Implemented | 3/4 | 9.6 | **Low** | — |
| `CTL-ID-02` | Authorized Software & SaaS Inventory | `ID.AM-02` | `CIS 2.1` (IG1) | CM-8, CM-7 | A.5.9, A.8.19 | Partial | 2/4 | 24.0 | **Medium** | — |
| `CTL-ID-03` | Data Classification & Sensitive Data Mapping | `ID.AM-07` | `CIS 3.1` (IG1) | RA-2, MP-3 | A.5.12, A.5.13 | Ad Hoc | 1/4 | 48.0 | **High** | — |
| `CTL-ID-04` | Continuous Vulnerability Scanning & Prioritization | `ID.RA-01` | `CIS 7.5` (IG2) | RA-5 | A.8.8 | Implemented | 3/4 | 12.0 | **Low** | — |
| `CTL-PR-01` | Multi-Factor Authentication (MFA) Enforcement | `PR.AA-03` | `CIS 6.5` (IG1) | IA-2(1), IA-2(2) | A.8.5 | Verified | 4/4 | 0.0 | **Compliant** | — |
| `CTL-PR-02` | Least Privilege & Periodic User Access Reviews | `PR.AA-05` | `CIS 6.8` (IG2) | AC-2, AC-6 | A.5.15, A.5.18 | Partial | 2/4 | 32.0 | **Medium** | Compensating Control Applied |
| `CTL-PR-03` | Encryption at Rest & in Transit | `PR.DS-01` | `CIS 3.10` (IG2) | SC-8, SC-28 | A.8.24 | Implemented | 3/4 | 30.0 | **Medium** | Unverified Claim |
| `CTL-PR-04` | Network Segmentation & Baseline Hardening | `PR.IR-01` | `CIS 12.2` (IG2) | SC-7, CM-6 | A.8.22, A.8.9 | Partial | 2/4 | 25.6 | **Medium** | Compensating Control Applied |
| `CTL-DE-01` | Centralized Audit Log Collection & Retention | `DE.CM-01` | `CIS 8.2` (IG1) | AU-2, AU-6, AU-11 | A.8.15 | Implemented | 3/4 | 16.0 | **Low** | Stale Evidence |
| `CTL-DE-02` | Endpoint Detection & Response (EDR) Coverage | `DE.CM-09` | `CIS 10.1` (IG1) | SI-3, SI-4 | A.8.7 | Verified | 4/4 | 0.0 | **Compliant** | — |
| `CTL-DE-03` | SIEM Correlation Rules & Anomaly Alerting | `DE.AE-02` | `CIS 8.11` (IG2) | SI-4, AU-6(3) | A.8.16 | Partial | 2/4 | 32.0 | **Medium** | — |
| `CTL-DE-04` | Continuous Threat Intelligence & Detection Tuning | `DE.AE-06` | `CIS 13.7` (IG3) | PM-16, SI-4 | A.5.7 | Ad Hoc | 1/4 | 27.0 | **Medium** | — |
| `CTL-RS-01` | Incident Response Plan & Runbooks | `RS.MA-01` | `CIS 17.4` (IG2) | IR-1, IR-8 | A.5.24, A.5.26 | Implemented | 3/4 | 9.0 | **Low** | — |
| `CTL-RS-02` | Annual Incident Response Tabletop Exercises | `RS.MA-04` | `CIS 17.7` (IG2) | IR-3 | A.5.24 | Not Implemented | 0/4 | 48.0 | **High** | — |
| `CTL-RS-03` | Automated Containment & Account Isolation | `RS.MI-01` | `CIS 17.6` (IG3) | IR-4 | A.5.26 | Partial | 2/4 | 24.0 | **Medium** | — |
| `CTL-RS-04` | Post-Incident Lessons Learned & Regulatory Reporting | `RS.CO-02` | `CIS 17.8` (IG2) | IR-4, IR-6 | A.5.27 | Implemented | 3/4 | 4.8 | **Low** | — |
| `CTL-RC-01` | Immutable & Offline Backup Architecture | `RC.RP-03` | `CIS 11.4` (IG1) | CP-9 | A.8.13 | Verified | 4/4 | 0.0 | **Compliant** | — |
| `CTL-RC-02` | Periodic Backup Restoration Testing | `RC.RP-04` | `CIS 11.5` (IG1) | CP-9(1), CP-4 | A.8.13 | Not Implemented | 0/4 | 64.0 | **High** | Compensating Control Applied |
| `CTL-RC-03` | Disaster Recovery Plan (DRP) & Failover Validation | `RC.RP-01` | `CIS 11.1` (IG2) | CP-2, CP-10 | A.5.29, A.5.30 | Partial | 2/4 | 30.0 | **Medium** | — |
| `CTL-RC-04` | Recovery Communication & Crisis Continuity | `RC.CO-03` | `CIS 17.5` (IG3) | CP-2, IR-6 | A.5.29 | Implemented | 3/4 | 3.6 | **Low** | — |
