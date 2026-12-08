"""Unit tests for the GRC NIST Control Audit Framework."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from nist_audit_framework.cli import main  # noqa: E402
from nist_audit_framework.engine import evaluate_control, run_assessment  # noqa: E402
from nist_audit_framework.loaders import (  # noqa: E402
    load_assessment_workbook,
    load_control_catalog,
)
from nist_audit_framework.models import AssessmentRecord  # noqa: E402


class TestNistAuditFramework(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog_path = ROOT_DIR / "data" / "control_catalog.json"
        cls.assessment_path = ROOT_DIR / "data" / "enterprise_assessment.csv"
        cls.catalog = load_control_catalog(cls.catalog_path)
        cls.assessments = load_assessment_workbook(cls.assessment_path)
        cls.as_of = date(2026, 12, 8)

    def test_catalog_covers_all_six_nist_csf_functions(self) -> None:
        self.assertEqual(len(self.catalog), 24)
        functions = {c.nist_csf_function for c in self.catalog}
        self.assertEqual(functions, {"GV", "ID", "PR", "DE", "RS", "RC"})

    def test_verified_control_is_compliant_with_zero_residual_risk(self) -> None:
        mfa_ctrl = next(c for c in self.catalog if c.control_id == "CTL-PR-01")
        ev = evaluate_control(mfa_ctrl, self.assessments["CTL-PR-01"], self.as_of)
        self.assertEqual(ev.effective_credit, 1.0)
        self.assertEqual(ev.residual_risk, 0.0)
        self.assertEqual(ev.risk_tier, "Compliant")
        self.assertEqual(ev.flags, [])

    def test_unverified_claim_caps_credit_and_flags_control(self) -> None:
        enc_ctrl = next(c for c in self.catalog if c.control_id == "CTL-PR-03")
        ev = evaluate_control(enc_ctrl, self.assessments["CTL-PR-03"], self.as_of)
        self.assertIn("Unverified Claim", ev.flags)
        self.assertEqual(ev.effective_credit, 0.50)
        # Inherent risk = 5 * 3 * 4 = 60.0 -> 50% gap -> 30.0 (Medium)
        self.assertEqual(ev.residual_risk, 30.0)
        self.assertEqual(ev.risk_tier, "Medium")

    def test_stale_evidence_triggers_flag_and_risk_floor(self) -> None:
        log_ctrl = next(c for c in self.catalog if c.control_id == "CTL-DE-01")
        ev = evaluate_control(
            log_ctrl,
            self.assessments["CTL-DE-01"],
            self.as_of,
            evidence_max_age_days=180,
        )
        self.assertIn("Stale Evidence", ev.flags)
        self.assertGreater(ev.days_since_review or 0, 180)
        # Inherent risk = 64.0, Implemented credit 0.85 -> 9.6, stale floor 25% = 16.0
        self.assertEqual(ev.residual_risk, 16.0)
        self.assertEqual(ev.risk_tier, "Low")

    def test_compensating_control_reduces_residual_risk_by_20_percent(self) -> None:
        restore_ctrl = next(c for c in self.catalog if c.control_id == "CTL-RC-02")
        ev = evaluate_control(restore_ctrl, self.assessments["CTL-RC-02"], self.as_of)
        self.assertIn("Compensating Control Applied", ev.flags)
        # Inherent risk = 5 * 4 * 4 = 80.0 -> 20% mitigation -> 64.0 (High)
        self.assertEqual(ev.residual_risk, 64.0)
        self.assertEqual(ev.risk_tier, "High")

    def test_missing_assessment_defaults_to_not_implemented(self) -> None:
        ctrl = self.catalog[0]
        ev = evaluate_control(ctrl, None, self.as_of)
        self.assertIn("Missing Assessment", ev.flags)
        self.assertEqual(ev.assessment.status, "Not Implemented")
        self.assertEqual(ev.residual_risk, ctrl.inherent_risk_score)

    def test_ig_scope_filtering(self) -> None:
        summary_ig1, eval_ig1, _ = run_assessment(
            self.catalog, self.assessments, self.as_of, ig_scope="IG1"
        )
        self.assertTrue(all(e.control.cis_ig == "IG1" for e in eval_ig1))
        self.assertEqual(summary_ig1.total_controls, len(eval_ig1))
        self.assertLess(summary_ig1.total_controls, len(self.catalog))

        summary_ig2, eval_ig2, _ = run_assessment(
            self.catalog, self.assessments, self.as_of, ig_scope="IG2"
        )
        self.assertTrue(all(e.control.cis_ig in {"IG1", "IG2"} for e in eval_ig2))
        self.assertGreater(summary_ig2.total_controls, summary_ig1.total_controls)

    def test_poam_prioritization_and_sla_due_dates(self) -> None:
        summary, _, poam = run_assessment(
            self.catalog, self.assessments, self.as_of, ig_scope="ALL"
        )
        self.assertEqual(summary.open_poam_count, len(poam))
        self.assertGreater(len(poam), 0)

        # First item should be Critical (CTL-GV-04, residual risk 80.0, 30-day SLA)
        top = poam[0]
        self.assertEqual(top.poam_id, "POAM-001")
        self.assertEqual(top.control_id, "CTL-GV-04")
        self.assertEqual(top.risk_tier, "Critical")
        self.assertEqual(top.sla_days, 30)
        self.assertEqual(top.due_date, "2027-01-07")

        # Verify monotonic non-increasing residual risk within same tier
        tier_rank = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        for prev, curr in zip(poam, poam[1:]):
            self.assertLessEqual(tier_rank[prev.risk_tier], tier_rank[curr.risk_tier])
            if prev.risk_tier == curr.risk_tier:
                self.assertGreaterEqual(prev.residual_risk, curr.residual_risk)

    def test_cli_generates_all_four_report_formats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            rc = main(
                [
                    "--catalog",
                    str(self.catalog_path),
                    "--assessment",
                    str(self.assessment_path),
                    "--as-of",
                    "2026-12-08",
                    "--output-dir",
                    str(out_dir),
                ]
            )
            self.assertEqual(rc, 0)

            html_path = out_dir / "audit_dashboard.html"
            md_path = out_dir / "audit_report.md"
            csv_path = out_dir / "poam_remediation.csv"
            json_path = out_dir / "audit_results.json"

            for p in (html_path, md_path, csv_path, json_path):
                self.assertTrue(p.exists(), f"Expected report not found: {p}")

            payload = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["total_controls"], 24)
            self.assertEqual(len(payload["controls"]), 24)
            self.assertEqual(len(payload["poam"]), payload["summary"]["open_poam_count"])

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), payload["summary"]["open_poam_count"])

            html_text = html_path.read_text(encoding="utf-8")
            self.assertIn("NIST CSF 2.0 &amp; CIS Controls v8 Compliance Dashboard", html_text)
            self.assertIn("CTL-GV-04", html_text)


if __name__ == "__main__":
    unittest.main()
