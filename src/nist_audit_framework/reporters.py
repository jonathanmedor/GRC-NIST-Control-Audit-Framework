"""Multi-format report generators (HTML dashboard, Markdown, CSV POA&M, JSON)."""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path

from .models import AuditSummary, EvaluatedControl, PoamItem


def write_json_report(
    summary: AuditSummary,
    evaluated: list[EvaluatedControl],
    poam_items: list[PoamItem],
    output_path: Path,
) -> Path:
    """Write full structured audit results and POA&M items to JSON."""
    payload = {
        "summary": summary.to_dict(),
        "controls": [item.to_dict() for item in evaluated],
        "poam": [item.to_dict() for item in poam_items],
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


def write_poam_csv(poam_items: list[PoamItem], output_path: Path) -> Path:
    """Write prioritized POA&M remediation tracker to CSV."""
    fieldnames = [
        "poam_id",
        "control_id",
        "control_title",
        "nist_csf_subcategory",
        "cis_control",
        "cis_ig",
        "risk_tier",
        "residual_risk",
        "current_status",
        "owner",
        "gap_summary",
        "recommended_action",
        "sla_days",
        "due_date",
        "flags",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for item in poam_items:
            writer.writerow(
                {
                    "poam_id": item.poam_id,
                    "control_id": item.control_id,
                    "control_title": item.control_title,
                    "nist_csf_subcategory": item.nist_csf_subcategory,
                    "cis_control": item.cis_control,
                    "cis_ig": item.cis_ig,
                    "risk_tier": item.risk_tier,
                    "residual_risk": item.residual_risk,
                    "current_status": item.current_status,
                    "owner": item.owner,
                    "gap_summary": item.gap_summary,
                    "recommended_action": item.recommended_action,
                    "sla_days": item.sla_days,
                    "due_date": item.due_date,
                    "flags": "; ".join(item.flags),
                }
            )
    return output_path


def write_markdown_report(
    summary: AuditSummary,
    evaluated: list[EvaluatedControl],
    poam_items: list[PoamItem],
    output_path: Path,
) -> Path:
    """Write an executive Markdown compliance report with crosswalks and POA&M."""
    lines: list[str] = [
        "# NIST CSF 2.0 & CIS Controls v8 Compliance Audit Report",
        "",
        f"- **Assessment Date:** `{summary.as_of_date}`",
        f"- **CIS Scope:** `{summary.ig_scope}`",
        f"- **Evidence Freshness Policy:** `<= {summary.evidence_max_age_days} days`",
        f"- **Controls Assessed:** `{summary.total_controls}`",
        f"- **Overall Compliance Score:** `{summary.overall_compliance_pct}%`",
        f"- **Average Maturity:** `{summary.avg_maturity} / 4.00`",
        f"- **Average Inherent Risk:** `{summary.avg_inherent_risk}` -> **Residual Risk:** `{summary.avg_residual_risk}` (`{summary.risk_reduction_pct}%` risk reduction)",
        f"- **Open POA&M Items:** `{summary.open_poam_count}`",
        "",
        "## NIST CSF 2.0 Function Readiness",
        "",
        "| Function | Controls | Compliant | Compliance % | Avg Maturity | Avg Residual Risk |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for fn in summary.by_function:
        lines.append(
            f"| **{fn.function_code}** — {fn.function_name} | {fn.control_count} | "
            f"{fn.compliant_count} | {fn.compliance_pct}% | {fn.avg_maturity:.2f} | "
            f"{fn.avg_residual_risk:.1f} |"
        )

    lines.extend(
        [
            "",
            "## CIS Controls v8 Implementation Group Summary",
            "",
            "| Implementation Group | Controls | Compliance % | Avg Residual Risk |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for ig, metrics in summary.by_cis_ig.items():
        lines.append(
            f"| **{ig}** | {metrics['control_count']} | "
            f"{metrics['compliance_pct']}% | {metrics['avg_residual_risk']} |"
        )

    lines.extend(
        [
            "",
            "## Risk Tier Distribution",
            "",
            "| Risk Tier | Count |",
            "| --- | ---: |",
        ]
    )
    for tier, count in summary.by_risk_tier.items():
        lines.append(f"| {tier} | {count} |")

    lines.extend(
        [
            "",
            "## Prioritized POA&M Remediation Plan",
            "",
            "| POA&M ID | Control | NIST CSF | CIS v8 | Risk Tier | Residual Risk | Owner | Due Date | Recommended Action |",
            "| --- | --- | --- | --- | --- | ---: | --- | --- | --- |",
        ]
    )
    for item in poam_items:
        lines.append(
            f"| `{item.poam_id}` | `{item.control_id}` {item.control_title} | "
            f"`{item.nist_csf_subcategory}` | `{item.cis_control}` ({item.cis_ig}) | "
            f"**{item.risk_tier}** | {item.residual_risk:.1f} | {item.owner} | "
            f"`{item.due_date}` | {item.recommended_action} |"
        )

    lines.extend(
        [
            "",
            "## Full Control Assessment Matrix",
            "",
            "| Control ID | Title | NIST CSF | CIS v8 | NIST 800-53 | ISO 27001 | Status | Maturity | Residual Risk | Tier | Flags |",
            "| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | --- |",
        ]
    )
    for ev in evaluated:
        c = ev.control
        a = ev.assessment
        flags_str = ", ".join(ev.flags) if ev.flags else "—"
        lines.append(
            f"| `{c.control_id}` | {c.title} | `{c.nist_csf_subcategory}` | "
            f"`{c.cis_control}` ({c.cis_ig}) | {', '.join(c.nist_800_53)} | "
            f"{', '.join(c.iso_27001)} | {a.status} | {a.maturity_level}/4 | "
            f"{ev.residual_risk:.1f} | **{ev.risk_tier}** | {flags_str} |"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path


def _badge_class(tier: str) -> str:
    return {
        "Critical": "badge-critical",
        "High": "badge-high",
        "Medium": "badge-medium",
        "Low": "badge-low",
        "Compliant": "badge-compliant",
    }.get(tier, "badge-low")


def write_html_dashboard(
    summary: AuditSummary,
    evaluated: list[EvaluatedControl],
    poam_items: list[PoamItem],
    output_path: Path,
) -> Path:
    """Write a standalone, interactive HTML compliance & POA&M dashboard."""
    fn_bars_html: list[str] = []
    for fn in summary.by_function:
        bar_color = (
            "#10b981"
            if fn.compliance_pct >= 80
            else "#f59e0b"
            if fn.compliance_pct >= 55
            else "#ef4444"
        )
        fn_bars_html.append(
            f"""
            <div class="fn-row">
              <div class="fn-label">
                <span class="fn-code">{html.escape(fn.function_code)}</span>
                <span>{html.escape(fn.function_name)}</span>
                <span class="fn-meta">({fn.compliant_count}/{fn.control_count} compliant · Mat {fn.avg_maturity:.2f}/4 · Risk {fn.avg_residual_risk:.1f})</span>
              </div>
              <div class="bar-track">
                <div class="bar-fill" style="width:{fn.compliance_pct}%; background:{bar_color};"></div>
              </div>
              <div class="fn-pct">{fn.compliance_pct:.1f}%</div>
            </div>
            """
        )

    ig_pills_html: list[str] = []
    for ig, m in summary.by_cis_ig.items():
        ig_pills_html.append(
            f"""
            <div class="ig-pill">
              <div class="ig-title">CIS {html.escape(ig)}</div>
              <div class="ig-val">{m['compliance_pct']}%</div>
              <div class="ig-sub">{m['control_count']} controls · Avg Risk {m['avg_residual_risk']}</div>
            </div>
            """
        )

    control_rows_html: list[str] = []
    for ev in evaluated:
        c = ev.control
        a = ev.assessment
        flags_html = (
            "".join(f'<span class="flag-chip">{html.escape(fl)}</span>' for fl in ev.flags)
            if ev.flags
            else '<span class="muted">—</span>'
        )
        evd_text = html.escape(a.evidence_ref) if a.evidence_ref else '<span class="muted">None</span>'
        search_blob = html.escape(
            f"{c.control_id} {c.title} {c.nist_csf_subcategory} {c.cis_control} "
            f"{' '.join(c.nist_800_53)} {' '.join(c.iso_27001)} {a.owner} {a.status} {' '.join(ev.flags)}".lower()
        )
        control_rows_html.append(
            f"""
            <tr data-fn="{html.escape(c.nist_csf_function)}" data-tier="{html.escape(ev.risk_tier)}" data-ig="{html.escape(c.cis_ig)}" data-search="{search_blob}">
              <td><code>{html.escape(c.control_id)}</code></td>
              <td><strong>{html.escape(c.title)}</strong><div class="subtext">{html.escape(a.notes)}</div></td>
              <td><code>{html.escape(c.nist_csf_subcategory)}</code><div class="subtext">{html.escape(c.cis_control)} ({html.escape(c.cis_ig)})</div></td>
              <td><div class="subtext">800-53: {html.escape(', '.join(c.nist_800_53))}</div><div class="subtext">ISO: {html.escape(', '.join(c.iso_27001))}</div></td>
              <td>{html.escape(a.status)}<div class="subtext">Maturity {a.maturity_level}/4</div></td>
              <td>{evd_text}<div class="subtext">Owner: {html.escape(a.owner)}</div></td>
              <td class="num">{ev.inherent_risk:.1f} &rarr; <strong>{ev.residual_risk:.1f}</strong></td>
              <td><span class="badge {_badge_class(ev.risk_tier)}">{html.escape(ev.risk_tier)}</span></td>
              <td>{flags_html}</td>
            </tr>
            """
        )

    poam_rows_html: list[str] = []
    for item in poam_items:
        search_blob = html.escape(
            f"{item.poam_id} {item.control_id} {item.control_title} {item.nist_csf_subcategory} "
            f"{item.cis_control} {item.owner} {item.risk_tier} {item.gap_summary}".lower()
        )
        poam_rows_html.append(
            f"""
            <tr data-tier="{html.escape(item.risk_tier)}" data-ig="{html.escape(item.cis_ig)}" data-search="{search_blob}">
              <td><code>{html.escape(item.poam_id)}</code></td>
              <td><code>{html.escape(item.control_id)}</code><div class="subtext">{html.escape(item.control_title)}</div></td>
              <td><code>{html.escape(item.nist_csf_subcategory)}</code><div class="subtext">{html.escape(item.cis_control)} ({html.escape(item.cis_ig)})</div></td>
              <td><span class="badge {_badge_class(item.risk_tier)}">{html.escape(item.risk_tier)}</span><div class="subtext">Score: {item.residual_risk:.1f}</div></td>
              <td>{html.escape(item.owner)}</td>
              <td><code>{html.escape(item.due_date)}</code><div class="subtext">{item.sla_days}-day SLA</div></td>
              <td>{html.escape(item.gap_summary)}</td>
              <td>{html.escape(item.recommended_action)}</td>
            </tr>
            """
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>NIST CSF 2.0 &amp; CIS v8 Compliance Dashboard</title>
<style>
  :root {{
    --bg: #0f172a; --surface: #1e293b; --surface-2: #0b1220; --border: #334155;
    --text: #f8fafc; --muted: #94a3b8; --accent: #38bdf8;
    --crit: #ef4444; --high: #f97316; --med: #eab308; --low: #3b82f6; --ok: #10b981;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
  .container {{ max-width: 1360px; margin: 0 auto; padding: 28px 24px 48px; }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; }}
  h1 {{ margin: 0; font-size: 1.65rem; letter-spacing: -0.02em; }}
  .meta-line {{ color: var(--muted); font-size: 0.9rem; margin-top: 4px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin-bottom: 24px; }}
  .kpi {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; }}
  .kpi-label {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }}
  .kpi-value {{ font-size: 1.7rem; font-weight: 700; margin-top: 4px; }}
  .kpi-sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 2px; }}
  .panel-grid {{ display: grid; grid-template-columns: 2fr 1fr; gap: 18px; margin-bottom: 26px; }}
  @media (max-width: 960px) {{ .panel-grid {{ grid-template-columns: 1fr; }} }}
  .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; }}
  .panel h2 {{ margin: 0 0 14px; font-size: 1.05rem; }}
  .fn-row {{ display: grid; grid-template-columns: 2.2fr 2fr 56px; align-items: center; gap: 12px; margin-bottom: 10px; font-size: 0.88rem; }}
  .fn-code {{ display: inline-block; width: 32px; text-align: center; font-weight: 700; background: var(--surface-2); border: 1px solid var(--border); border-radius: 4px; margin-right: 6px; color: var(--accent); }}
  .fn-meta {{ color: var(--muted); font-size: 0.78rem; margin-left: 6px; }}
  .bar-track {{ height: 10px; background: var(--surface-2); border-radius: 999px; overflow: hidden; border: 1px solid var(--border); }}
  .bar-fill {{ height: 100%; border-radius: 999px; }}
  .fn-pct {{ text-align: right; font-weight: 600; }}
  .ig-grid {{ display: grid; gap: 10px; }}
  .ig-pill {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px; display: flex; justify-content: space-between; align-items: center; }}
  .ig-title {{ font-weight: 700; color: var(--accent); }}
  .ig-val {{ font-size: 1.25rem; font-weight: 700; }}
  .ig-sub {{ font-size: 0.78rem; color: var(--muted); }}
  .tabs {{ display: flex; gap: 8px; margin-bottom: 14px; }}
  .tab-btn {{ background: var(--surface); color: var(--muted); border: 1px solid var(--border); padding: 9px 16px; border-radius: 8px; cursor: pointer; font-weight: 600; }}
  .tab-btn.active {{ background: var(--accent); color: #0f172a; border-color: var(--accent); }}
  .controls-bar {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
  .controls-bar input, .controls-bar select {{ background: var(--surface); color: var(--text); border: 1px solid var(--border); border-radius: 7px; padding: 8px 12px; font-size: 0.88rem; }}
  .controls-bar input {{ flex: 1; min-width: 220px; }}
  .table-wrap {{ overflow-x: auto; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
  th, td {{ padding: 11px 12px; text-align: left; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ background: var(--surface-2); color: var(--muted); font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.05em; position: sticky; top: 0; }}
  tr:hover td {{ background: rgba(56, 189, 248, 0.05); }}
  code {{ background: var(--surface-2); padding: 2px 5px; border-radius: 4px; font-size: 0.82rem; color: #e2e8f0; }}
  .subtext {{ color: var(--muted); font-size: 0.78rem; margin-top: 2px; }}
  .muted {{ color: var(--muted); }}
  .num {{ white-space: nowrap; }}
  .badge {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 0.76rem; font-weight: 700; }}
  .badge-critical {{ background: rgba(239,68,68,0.18); color: #fca5a5; border: 1px solid var(--crit); }}
  .badge-high {{ background: rgba(249,115,22,0.18); color: #fdba74; border: 1px solid var(--high); }}
  .badge-medium {{ background: rgba(234,179,8,0.18); color: #fde047; border: 1px solid var(--med); }}
  .badge-low {{ background: rgba(59,130,246,0.18); color: #93c5fd; border: 1px solid var(--low); }}
  .badge-compliant {{ background: rgba(16,185,129,0.18); color: #6ee7b7; border: 1px solid var(--ok); }}
  .flag-chip {{ display: inline-block; margin: 0 4px 4px 0; padding: 2px 7px; border-radius: 4px; font-size: 0.74rem; background: rgba(245,158,11,0.16); color: #fcd34d; border: 1px solid rgba(245,158,11,0.45); }}
  .hidden {{ display: none; }}
  footer {{ margin-top: 24px; color: var(--muted); font-size: 0.8rem; text-align: center; }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>NIST CSF 2.0 &amp; CIS Controls v8 Compliance Dashboard</h1>
      <div class="meta-line">Assessment Date: <code>{html.escape(summary.as_of_date)}</code> &middot; Scope: <code>{html.escape(summary.ig_scope)}</code> &middot; Evidence Max Age: <code>{summary.evidence_max_age_days} days</code></div>
    </div>
    <div class="meta-line">GRC-NIST-Control-Audit-Framework</div>
  </header>

  <section class="kpi-grid">
    <div class="kpi">
      <div class="kpi-label">Overall Compliance</div>
      <div class="kpi-value" style="color: var(--accent);">{summary.overall_compliance_pct:.1f}%</div>
      <div class="kpi-sub">{summary.total_controls} baseline controls assessed</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Average Maturity</div>
      <div class="kpi-value">{summary.avg_maturity:.2f} <span style="font-size:0.95rem;color:var(--muted);">/ 4.00</span></div>
      <div class="kpi-sub">{summary.by_risk_tier.get('Compliant', 0)} fully compliant controls</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Avg Residual Risk</div>
      <div class="kpi-value">{summary.avg_residual_risk:.1f} <span style="font-size:0.95rem;color:var(--muted);">/ 100</span></div>
      <div class="kpi-sub">Down from {summary.avg_inherent_risk:.1f} inherent ({summary.risk_reduction_pct:.1f}% reduction)</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Open POA&amp;M Items</div>
      <div class="kpi-value" style="color: var(--high);">{summary.open_poam_count}</div>
      <div class="kpi-sub">Crit: {summary.by_risk_tier.get('Critical', 0)} &middot; High: {summary.by_risk_tier.get('High', 0)} &middot; Med: {summary.by_risk_tier.get('Medium', 0)} &middot; Low: {summary.by_risk_tier.get('Low', 0)}</div>
    </div>
  </section>

  <section class="panel-grid">
    <div class="panel">
      <h2>NIST CSF 2.0 Function Readiness</h2>
      {''.join(fn_bars_html)}
    </div>
    <div class="panel">
      <h2>CIS v8 Implementation Groups</h2>
      <div class="ig-grid">
        {''.join(ig_pills_html)}
      </div>
    </div>
  </section>

  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('controls', this)">Control Assessment Matrix ({summary.total_controls})</button>
    <button class="tab-btn" onclick="switchTab('poam', this)">Prioritized POA&amp;M Plan ({summary.open_poam_count})</button>
  </div>

  <div class="controls-bar">
    <input id="searchInput" type="search" placeholder="Search by Control ID, NIST CSF, CIS, 800-53, ISO 27001, owner, or flag..." oninput="applyFilters()" />
    <select id="fnFilter" onchange="applyFilters()">
      <option value="">All NIST Functions</option>
      <option value="GV">GV — Govern</option>
      <option value="ID">ID — Identify</option>
      <option value="PR">PR — Protect</option>
      <option value="DE">DE — Detect</option>
      <option value="RS">RS — Respond</option>
      <option value="RC">RC — Recover</option>
    </select>
    <select id="tierFilter" onchange="applyFilters()">
      <option value="">All Risk Tiers</option>
      <option value="Critical">Critical</option>
      <option value="High">High</option>
      <option value="Medium">Medium</option>
      <option value="Low">Low</option>
      <option value="Compliant">Compliant</option>
    </select>
    <select id="igFilter" onchange="applyFilters()">
      <option value="">All CIS IGs</option>
      <option value="IG1">IG1</option>
      <option value="IG2">IG2</option>
      <option value="IG3">IG3</option>
    </select>
  </div>

  <div id="tab-controls" class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Control</th>
          <th>Title &amp; Notes</th>
          <th>NIST CSF / CIS v8</th>
          <th>Crosswalk</th>
          <th>Status</th>
          <th>Evidence &amp; Owner</th>
          <th>Risk (Inh &rarr; Res)</th>
          <th>Risk Tier</th>
          <th>Audit Flags</th>
        </tr>
      </thead>
      <tbody id="controlsBody">
        {''.join(control_rows_html)}
      </tbody>
    </table>
  </div>

  <div id="tab-poam" class="table-wrap hidden">
    <table>
      <thead>
        <tr>
          <th>POA&amp;M ID</th>
          <th>Control</th>
          <th>Framework Ref</th>
          <th>Risk Tier</th>
          <th>Owner</th>
          <th>Due Date</th>
          <th>Gap Summary</th>
          <th>Recommended Action</th>
        </tr>
      </thead>
      <tbody id="poamBody">
        {''.join(poam_rows_html)}
      </tbody>
    </table>
  </div>

  <footer>Generated by GRC-NIST-Control-Audit-Framework &middot; 100% synthetic sample dataset</footer>
</div>

<script>
  function switchTab(tabName, btn) {{
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-controls').classList.toggle('hidden', tabName !== 'controls');
    document.getElementById('tab-poam').classList.toggle('hidden', tabName !== 'poam');
    document.getElementById('fnFilter').style.display = tabName === 'controls' ? '' : 'none';
    applyFilters();
  }}

  function applyFilters() {{
    const q = document.getElementById('searchInput').value.trim().toLowerCase();
    const fn = document.getElementById('fnFilter').value;
    const tier = document.getElementById('tierFilter').value;
    const ig = document.getElementById('igFilter').value;

    document.querySelectorAll('#controlsBody tr').forEach(row => {{
      const ok = (!q || row.dataset.search.includes(q))
        && (!fn || row.dataset.fn === fn)
        && (!tier || row.dataset.tier === tier)
        && (!ig || row.dataset.ig === ig);
      row.style.display = ok ? '' : 'none';
    }});

    document.querySelectorAll('#poamBody tr').forEach(row => {{
      const ok = (!q || row.dataset.search.includes(q))
        && (!tier || row.dataset.tier === tier)
        && (!ig || row.dataset.ig === ig);
      row.style.display = ok ? '' : 'none';
    }});
  }}
</script>
</body>
</html>
"""
    output_path.write_text(doc, encoding="utf-8")
    return output_path
