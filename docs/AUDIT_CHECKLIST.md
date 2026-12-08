# Enterprise Control Audit Field Checklist (NIST CSF 2.0 & CIS v8)

Use this checklist during interviews, walkthroughs, and evidence collection before recording results in `data/enterprise_assessment.csv`.

---

## Govern (`GV`)
- [ ] **CTL-GV-01 (`GV.OC-01` / `CIS 14.1`):** Board-approved Information Security Policy signed and reviewed within the last 12 months.
- [ ] **CTL-GV-02 (`GV.RM-01` / `CIS 17.1`):** Active Enterprise Risk Register with owners, quantitative scores, and quarterly executive review minutes.
- [ ] **CTL-GV-03 (`GV.RR-02` / `CIS 17.2`):** Published cybersecurity RACI matrix defining control ownership and escalation authority.
- [ ] **CTL-GV-04 (`GV.SC-06` / `CIS 15.2`):** Tier-1 vendor inventory with current SOC 2 Type II / ISO 27001 reports and security addenda.

## Identify (`ID`)
- [ ] **CTL-ID-01 (`ID.AM-01` / `CIS 1.1`):** Automated CMDB/hardware inventory reconciled against MDM, DHCP, and cloud APIs.
- [ ] **CTL-ID-02 (`ID.AM-02` / `CIS 2.1`):** Approved software/SaaS inventory with active tracking for unsupported/EOL packages.
- [ ] **CTL-ID-03 (`ID.AM-07` / `CIS 3.1`):** Data classification policy and inventory of repositories storing Confidential/Restricted data.
- [ ] **CTL-ID-04 (`ID.RA-01` / `CIS 7.5`):** Authenticated weekly vulnerability scan reports and SLA compliance metrics for Critical/High CVEs.

## Protect (`PR`)
- [ ] **CTL-PR-01 (`PR.AA-03` / `CIS 6.5`):** IdP/VPN conditional access export verifying 100% MFA enforcement for remote and privileged users.
- [ ] **CTL-PR-02 (`PR.AA-05` / `CIS 6.8`):** Quarterly User Access Review (UAR) sign-offs, SoD conflict checks, and termination revocation logs.
- [ ] **CTL-PR-03 (`PR.DS-01` / `CIS 3.10`):** TLS 1.2+ scan results and KMS/disk encryption status exports (AES-256).
- [ ] **CTL-PR-04 (`PR.IR-01` / `CIS 12.2`):** Firewall/VLAN segmentation diagrams, ACL exports, and CIS benchmark hardening compliance reports.

## Detect (`DE`)
- [ ] **CTL-DE-01 (`DE.CM-01` / `CIS 8.2`):** SIEM ingestion health verification covering AD, Syslog, firewall, and cloud logs (>= 90-day hot retention).
- [ ] **CTL-DE-02 (`DE.CM-09` / `CIS 10.1`):** EDR sensor coverage report reconciled against CMDB (>= 98% active coverage, tamper protection enabled).
- [ ] **CTL-DE-03 (`DE.AE-02` / `CIS 8.11`):** Active SIEM correlation rule catalog mapped to MITRE ATT&CK and alert triage SLA metrics.
- [ ] **CTL-DE-04 (`DE.AE-06` / `CIS 13.7`):** Threat intelligence ingestion workflow and quarterly detection validation / purple-team summaries.

## Respond (`RS`)
- [ ] **CTL-RS-01 (`RS.MA-01` / `CIS 17.4`):** Current Incident Response Plan and scenario playbooks (ransomware, BEC, exfiltration) updated within 12 months.
- [ ] **CTL-RS-02 (`RS.MA-04` / `CIS 17.7`):** After-action report from an annual cross-functional IR tabletop exercise.
- [ ] **CTL-RS-03 (`RS.MI-01` / `CIS 17.6`):** Tested endpoint isolation and IdP session-revocation procedures (< 15-minute containment target).
- [ ] **CTL-RS-04 (`RS.CO-02` / `CIS 17.8`):** Post-incident Root Cause Analysis (RCA) templates and regulatory breach notification timelines.

## Recover (`RC`)
- [ ] **CTL-RC-01 (`RC.RP-03` / `CIS 11.4`):** 3-2-1 backup configuration showing immutable/air-gapped copies with isolated admin credentials.
- [ ] **CTL-RC-02 (`RC.RP-04` / `CIS 11.5`):** Quarterly backup restoration test logs verifying data integrity and RTO/RPO targets.
- [ ] **CTL-RC-03 (`RC.RP-01` / `CIS 11.1`):** Disaster Recovery Plan with Tier-1 recovery sequence and annual failover test sign-off.
- [ ] **CTL-RC-04 (`RC.CO-03` / `CIS 17.5`):** Pre-approved out-of-band stakeholder and customer recovery communication templates.
