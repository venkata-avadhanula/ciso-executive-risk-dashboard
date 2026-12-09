#!/usr/bin/env python3
"""Generate a CISO vulnerability-risk briefing from a CSV file.

Uses synthetic/sample data by default. An optional OpenAI Responses API call
can draft the executive narrative. Without an API key, a deterministic
rule-based narrative is used.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Dict, Any

import pandas as pd
import matplotlib.pyplot as plt
from scan_coverage import calculate_scan_coverage
from dotenv import load_dotenv
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

REQUIRED_COLUMNS = [
    "period", "assets_total", "assets_scanned",
    "cloud_agent_assets", "authenticated_scan_assets", "unauthenticated_scan_assets",
    "critical_open",
    "high_open", "past_due", "mttr_days", "sla_compliance_pct", "kev_open"
]

def load_metrics(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")
    if df.empty:
        raise ValueError("CSV contains no data rows.")
    for col in REQUIRED_COLUMNS[1:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df[REQUIRED_COLUMNS[1:]].isna().any().any():
        raise ValueError("Numeric metric columns contain blank or non-numeric values.")
    if (df["assets_total"] <= 0).any():
        raise ValueError("assets_total must be greater than zero.")
    if ((df["assets_scanned"] < 0) | (df["assets_scanned"] > df["assets_total"])).any():
        raise ValueError("assets_scanned must be between 0 and assets_total.")
    if ((df["sla_compliance_pct"] < 0) | (df["sla_compliance_pct"] > 100)).any():
        raise ValueError("sla_compliance_pct must be between 0 and 100.")
    for _, row in df.iterrows():
        calculate_scan_coverage(
            row["assets_total"], row["cloud_agent_assets"],
            row["authenticated_scan_assets"], row["unauthenticated_scan_assets"]
        )
    return df.sort_values("period").reset_index(drop=True)

def calculate_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    latest = df.iloc[-1]
    first = df.iloc[0]
    coverage = latest.assets_scanned / latest.assets_total * 100
    modality_coverage = calculate_scan_coverage(
        latest.assets_total, latest.cloud_agent_assets,
        latest.authenticated_scan_assets, latest.unauthenticated_scan_assets
    )
    return {
        "period": str(latest.period),
        "assets_total": int(latest.assets_total),
        "assets_scanned": int(latest.assets_scanned),
        "coverage_pct": coverage,
        **modality_coverage,
        "critical_open": int(latest.critical_open),
        "high_open": int(latest.high_open),
        "past_due": int(latest.past_due),
        "mttr_days": float(latest.mttr_days),
        "sla_compliance_pct": float(latest.sla_compliance_pct),
        "kev_open": int(latest.kev_open),
        "critical_change": int(latest.critical_open - first.critical_open),
        "mttr_change": float(latest.mttr_days - first.mttr_days),
        "sla_change": float(latest.sla_compliance_pct - first.sla_compliance_pct),
    }

def fallback_narrative(m: Dict[str, Any]) -> str:
    direction = "increased" if m["critical_change"] > 0 else "decreased" if m["critical_change"] < 0 else "remained unchanged"
    mttr_direction = "increased" if m["mttr_change"] > 0 else "improved" if m["mttr_change"] < 0 else "was unchanged"
    return (
        f"For {m['period']}, scan coverage is {m['coverage_pct']:.1f}% "
        f"({m['assets_scanned']:,} of {m['assets_total']:,} assets). "
        f"There are {m['critical_open']:,} open critical and {m['high_open']:,} open high vulnerabilities, "
        f"including {m['kev_open']:,} open items associated with the CISA Known Exploited Vulnerabilities catalogue. "
        f"Critical findings have {direction} by {abs(m['critical_change']):,} since the first period in this sample. "
        f"Mean time to remediate is {m['mttr_days']:.1f} days and {mttr_direction} by "
        f"{abs(m['mttr_change']):.1f} days across the sample. SLA compliance is "
        f"{m['sla_compliance_pct']:.1f}%, with {m['past_due']:,} findings past due. "
        "Prioritize validated KEV exposure, overdue critical findings, and assets missing from authenticated scan coverage."
    )

def llm_narrative(m: Dict[str, Any]) -> str:
    """Use OpenAI Responses API if configured; otherwise return local narrative."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY not set; using rule-based executive narrative.")
        return fallback_narrative(m)
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-6.2-astra")
        prompt = (
            "Write a concise, evidence-bound CISO briefing paragraph (100-140 words) "
            "from these synthetic vulnerability-management metrics. Do not invent causes, "
            "risk ratings, business impacts, owners, or actions not supported by the data. "
            "Explicitly call the data synthetic demonstration data. Distinguish observed metrics "
            "from recommendations. Metrics JSON: " + str(m)
        )
        response = client.responses.create(model=model, input=prompt)
        text = getattr(response, "output_text", "").strip()
        if not text:
            raise RuntimeError("The model returned no output text.")
        return text
    except Exception as exc:
        print(f"LLM request failed ({exc}); using rule-based executive narrative.")
        return fallback_narrative(m)

def make_charts(df: pd.DataFrame, chart_dir: Path) -> Dict[str, Path]:
    chart_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(df["period"], df["critical_open"], marker="o", label="Open critical")
    ax.plot(df["period"], df["high_open"], marker="o", label="Open high")
    ax.set_title("Open vulnerability backlog")
    ax.set_ylabel("Findings")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    paths["backlog"] = chart_dir / "backlog_trend.png"
    fig.savefig(paths["backlog"], dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(df["period"], df["mttr_days"], marker="o", label="MTTR (days)")
    ax.set_title("Mean time to remediate")
    ax.set_ylabel("Days")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    paths["mttr"] = chart_dir / "mttr_trend.png"
    fig.savefig(paths["mttr"], dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    coverage = df["assets_scanned"] / df["assets_total"] * 100
    ax.plot(df["period"], coverage, marker="o", label="Scan coverage")
    ax.plot(df["period"], df["sla_compliance_pct"], marker="o", label="SLA compliance")
    ax.set_title("Coverage and remediation SLA")
    ax.set_ylabel("Percent")
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    paths["coverage"] = chart_dir / "coverage_sla_trend.png"
    fig.savefig(paths["coverage"], dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    for column, label in [
        ("cloud_agent_assets", "Cloud Agent"),
        ("authenticated_scan_assets", "Authenticated network scan"),
        ("unauthenticated_scan_assets", "Unauthenticated network scan"),
    ]:
        ax.plot(df["period"], df[column] / df["assets_total"] * 100, marker="o", label=label)
    ax.set_title("Coverage by discovery method (methods may overlap)")
    ax.set_ylabel("In-scope assets covered (%)")
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    paths["scan_modalities"] = chart_dir / "scan_modality_coverage.png"
    fig.savefig(paths["scan_modalities"], dpi=160)
    plt.close(fig)
    return paths

def add_text(slide, text, x, y, w, h, size=18, bold=False, color=(35, 45, 60)):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = RGBColor(*color)
    return box

def add_kpi(slide, x, y, title, value):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(2.85), Inches(1.15))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(242, 246, 250)
    shape.line.color.rgb = RGBColor(205, 215, 225)
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = RGBColor(80, 95, 110)
    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.size = Pt(23)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(20, 65, 110)

def build_presentation(df: pd.DataFrame, m: Dict[str, Any], narrative: str, output: Path, chart_paths: Dict[str, Path]):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Cover
    slide = prs.slides.add_slide(blank)
    add_text(slide, "CISO EXECUTIVE RISK BRIEFING", 0.7, 0.8, 11.8, 0.6, 28, True, (20, 65, 110))
    add_text(slide, "Vulnerability & Exposure Management", 0.75, 1.65, 11.6, 0.55, 22, True)
    add_text(slide, f"Reporting period: {m['period']}", 0.75, 2.35, 11.6, 0.4, 16)
    add_text(slide, "SYNTHETIC DEMONSTRATION DATA — NOT AN ACTUAL ENTERPRISE REPORT", 0.75, 6.45, 11.8, 0.35, 11, True, (170, 65, 45))

    # KPI slide
    slide = prs.slides.add_slide(blank)
    add_text(slide, "Executive snapshot", 0.55, 0.35, 12, 0.5, 26, True, (20, 65, 110))
    add_kpi(slide, 0.65, 1.25, "ASSET SCAN COVERAGE", f"{m['coverage_pct']:.1f}%")
    add_kpi(slide, 3.85, 1.25, "OPEN CRITICAL", f"{m['critical_open']:,}")
    add_kpi(slide, 7.05, 1.25, "OPEN KEV ITEMS", f"{m['kev_open']:,}")
    add_kpi(slide, 10.25, 1.25, "SLA COMPLIANCE", f"{m['sla_compliance_pct']:.1f}%")
    add_text(slide, "Executive narrative", 0.7, 3.0, 11.8, 0.4, 18, True)
    add_text(slide, narrative, 0.7, 3.5, 11.8, 2.6, 15)
    add_text(slide, "Interpretation should be validated by security, asset, and remediation owners before executive distribution.", 0.7, 6.65, 11.8, 0.35, 10, False, (100, 100, 100))

    # Backlog trend
    slide = prs.slides.add_slide(blank)
    add_text(slide, "Vulnerability backlog trend", 0.55, 0.3, 12, 0.5, 25, True, (20, 65, 110))
    slide.shapes.add_picture(str(chart_paths["backlog"]), Inches(0.8), Inches(1.05), width=Inches(11.8))

    # MTTR and coverage
    slide = prs.slides.add_slide(blank)
    add_text(slide, "Remediation performance and coverage", 0.55, 0.3, 12, 0.5, 25, True, (20, 65, 110))
    slide.shapes.add_picture(str(chart_paths["mttr"]), Inches(0.65), Inches(1.0), width=Inches(5.9))
    slide.shapes.add_picture(str(chart_paths["coverage"]), Inches(6.75), Inches(1.0), width=Inches(5.9))

    # Scan modality coverage
    slide = prs.slides.add_slide(blank)
    add_text(slide, "Coverage by scan modality", 0.55, 0.3, 12, 0.5, 25, True, (20, 65, 110))
    add_kpi(slide, 0.85, 1.0, "CLOUD AGENT", f"{m['cloud_agent_coverage_pct']:.1f}%")
    add_kpi(slide, 5.25, 1.0, "AUTHENTICATED SCAN", f"{m['authenticated_scan_coverage_pct']:.1f}%")
    add_kpi(slide, 9.65, 1.0, "UNAUTHENTICATED SCAN", f"{m['unauthenticated_scan_coverage_pct']:.1f}%")
    slide.shapes.add_picture(str(chart_paths["scan_modalities"]), Inches(0.8), Inches(2.55), width=Inches(11.8))
    add_text(slide, "Coverage percentages use the in-scope asset count as denominator. Modality populations can overlap; do not sum them.", 0.8, 6.75, 11.8, 0.35, 10, False, (100, 100, 100))

    # Priority focus
    slide = prs.slides.add_slide(blank)
    add_text(slide, "Suggested executive focus", 0.55, 0.3, 12, 0.5, 25, True, (20, 65, 110))
    focus = [
        f"Validate and prioritize {m['kev_open']:,} open KEV-associated findings against asset criticality and exposure.",
        f"Review {m['past_due']:,} past-due findings, beginning with critical severity and exploitable exposure.",
        f"Review aggregate scan blind spots: {m['assets_total'] - m['assets_scanned']:,} assets are not represented in the latest scanned-asset count.",
        f"Confirm ownership and remediation plans for the {m['critical_open']:,} open critical findings.",
    ]
    y = 1.25
    for item in focus:
        add_text(slide, "• " + item, 0.9, y, 11.6, 0.8, 18)
        y += 1.15
    add_text(slide, "These are data-led discussion prompts, not automated risk decisions.", 0.9, 6.35, 11.5, 0.4, 11, False, (100, 100, 100))

    # Data notes
    slide = prs.slides.add_slide(blank)
    add_text(slide, "Data definitions & limitations", 0.55, 0.3, 12, 0.5, 25, True, (20, 65, 110))
    notes = [
        "All included records are synthetic demonstration data.",
        "Aggregate scan coverage = assets_scanned / assets_total for each reporting period.",
        "Cloud Agent, authenticated network scan, and unauthenticated network scan coverage are reported separately against the in-scope asset denominator.",
        "Scan modality counts may overlap because an asset can be covered by more than one method; never add modality counts to infer unique assets.",
        "MTTR is supplied as a period-level metric; confirm its calculation and cohort definition in production.",
        "KEV count is a supplied count of open findings associated with the CISA KEV catalogue; validate mapping and freshness.",
        "This briefing does not calculate exploitability, business criticality, likelihood, or financial impact.",
        "Validate source completeness, deduplication, asset ownership, severity normalization, and reporting cut-off before use.",
    ]
    y = 1.05
    for note in notes:
        add_text(slide, "• " + note, 0.85, y, 11.7, 0.58, 13)
        y += 0.68

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)

def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Build a CISO vulnerability risk briefing PowerPoint.")
    parser.add_argument("--input", default="sample_data/vulnerability_metrics.csv", help="Input metrics CSV.")
    parser.add_argument("--output", default="output/ciso_risk_briefing.pptx", help="Output PowerPoint path.")
    parser.add_argument("--no-llm", action="store_true", help="Use rule-based narrative even if API key is configured.")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    df = load_metrics(input_path)
    metrics = calculate_metrics(df)
    narrative = fallback_narrative(metrics) if args.no_llm else llm_narrative(metrics)
    charts = make_charts(df, Path("output/charts"))
    build_presentation(df, metrics, narrative, output_path, charts)
    print(f"PowerPoint created: {output_path.resolve()}")
    print(f"Reporting period: {metrics['period']} | Scan coverage: {metrics['coverage_pct']:.1f}% | Open critical: {metrics['critical_open']}")

if __name__ == "__main__":
    main()
