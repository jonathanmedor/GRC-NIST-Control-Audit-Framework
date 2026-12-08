"""Command-line interface for the GRC NIST Control Audit Framework."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .engine import run_assessment
from .loaders import load_assessment_workbook, load_control_catalog
from .reporters import (
    write_html_dashboard,
    write_json_report,
    write_markdown_report,
    write_poam_csv,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nist-audit",
        description=(
            "Evaluate enterprise IT controls against NIST CSF 2.0 and CIS Controls v8, "
            "compute residual risk scores, and generate prioritized POA&M reports."
        ),
    )
    parser.add_argument(
        "--catalog",
        type=Path,
        default=Path("data/control_catalog.json"),
        help="Path to baseline control catalog JSON (default: data/control_catalog.json)",
    )
    parser.add_argument(
        "--assessment",
        type=Path,
        default=Path("data/enterprise_assessment.csv"),
        help="Path to enterprise assessment CSV (default: data/enterprise_assessment.csv)",
    )
    parser.add_argument(
        "--as-of",
        type=str,
        default=date.today().isoformat(),
        help="Audit reference date in YYYY-MM-DD format (default: today)",
    )
    parser.add_argument(
        "--ig-scope",
        choices=["IG1", "IG2", "IG3", "ALL"],
        default="ALL",
        help="CIS Implementation Group scope to evaluate (default: ALL)",
    )
    parser.add_argument(
        "--evidence-max-age",
        type=int,
        default=180,
        help="Maximum evidence age in days before flagging stale evidence (default: 180)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory where audit deliverables will be written (default: output)",
    )
    parser.add_argument(
        "--formats",
        nargs="+",
        choices=["html", "md", "csv", "json"],
        default=["html", "md", "csv", "json"],
        help="Report formats to generate (default: html md csv json)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    as_of_date = date.fromisoformat(args.as_of)
    catalog = load_control_catalog(args.catalog)
    assessments = load_assessment_workbook(args.assessment)

    summary, evaluated, poam_items = run_assessment(
        catalog=catalog,
        assessments=assessments,
        as_of_date=as_of_date,
        ig_scope=args.ig_scope,
        evidence_max_age_days=args.evidence_max_age,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []

    if "html" in args.formats:
        generated.append(
            write_html_dashboard(
                summary, evaluated, poam_items, args.output_dir / "audit_dashboard.html"
            )
        )
    if "md" in args.formats:
        generated.append(
            write_markdown_report(
                summary, evaluated, poam_items, args.output_dir / "audit_report.md"
            )
        )
    if "csv" in args.formats:
        generated.append(
            write_poam_csv(poam_items, args.output_dir / "poam_remediation.csv")
        )
    if "json" in args.formats:
        generated.append(
            write_json_report(
                summary, evaluated, poam_items, args.output_dir / "audit_results.json"
            )
        )

    print("=== GRC NIST CSF 2.0 & CIS v8 Control Audit Complete ===")
    print(f"As-Of Date         : {summary.as_of_date}")
    print(f"CIS IG Scope       : {summary.ig_scope}")
    print(f"Controls Assessed  : {summary.total_controls}")
    print(f"Overall Compliance : {summary.overall_compliance_pct:.1f}% (Avg Maturity {summary.avg_maturity:.2f}/4.00)")
    print(
        f"Risk Posture       : Inherent {summary.avg_inherent_risk:.1f} -> "
        f"Residual {summary.avg_residual_risk:.1f} ({summary.risk_reduction_pct:.1f}% reduction)"
    )
    print(
        "Risk Tiers         : "
        + ", ".join(f"{k}={v}" for k, v in summary.by_risk_tier.items())
    )
    print(f"Open POA&M Items   : {summary.open_poam_count}")
    print("Generated Reports:")
    for path in generated:
        print(f"  - {path.as_posix()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
