"""Executive cybersecurity scorecard calculations.

The Exposure Pressure Index is a transparent portfolio indicator, not a
probability of compromise, compliance rating, or substitute for risk analysis.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from typing import Any
import pandas as pd

REQUIRED_COLUMNS = ["period", "assets_total", "business_critical_assets", "open_critical", "kev_open", "overdue_findings", "business_critical_open", "sla_met", "sla_total"]

def load_scorecard(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("CSV contains no data rows.")
    for column in REQUIRED_COLUMNS[1:]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame[REQUIRED_COLUMNS[1:]].isna().any().any():
        raise ValueError("Scorecard numeric columns contain blank or non-numeric values.")
    if (frame[REQUIRED_COLUMNS[1:]] < 0).any().any():
        raise ValueError("Scorecard counts cannot be negative.")
    if (frame["assets_total"] <= 0).any() or (frame["sla_total"] <= 0).any():
        raise ValueError("assets_total and sla_total must be greater than zero.")
    checks = [
        ("business_critical_assets", "assets_total"),
        ("business_critical_open", "business_critical_assets"),
        ("kev_open", "open_critical"),
        ("overdue_findings", "open_critical"),
        ("sla_met", "sla_total"),
    ]
    for child, parent in checks:
        if (frame[child] > frame[parent]).any():
            raise ValueError(f"{child} cannot exceed {parent}.")
    return frame.sort_values("period").reset_index(drop=True)

def calculate_scorecard(row: pd.Series | dict[str, Any]) -> dict[str, Any]:
    total = float(row["assets_total"])
    critical_assets = float(row["business_critical_assets"])
    sla_total = float(row["sla_total"])
    kev_ratio = min(float(row["kev_open"]) / total, 1.0)
    overdue_ratio = min(float(row["overdue_findings"]) / total, 1.0)
    business_ratio = float(row["business_critical_open"]) / critical_assets if critical_assets else 0.0
    sla_miss_rate = 1.0 - float(row["sla_met"]) / sla_total
    index = 100 * (0.30 * kev_ratio + 0.25 * overdue_ratio + 0.25 * business_ratio + 0.20 * sla_miss_rate)
    return {
        "period": str(row["period"]),
        "assets_total": int(total),
        "open_critical": int(row["open_critical"]),
        "kev_open": int(row["kev_open"]),
        "overdue_findings": int(row["overdue_findings"]),
        "business_critical_open": int(row["business_critical_open"]),
        "business_critical_assets": int(critical_assets),
        "sla_compliance_pct": float(row["sla_met"]) / sla_total * 100,
        "kev_per_100_assets": float(row["kev_open"]) / total * 100,
        "business_critical_exposure_pct": business_ratio * 100,
        "exposure_pressure_index": index,
    }

def build_trend(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return [calculate_scorecard(row) for _, row in frame.iterrows()]

def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate executive cybersecurity scorecard KPIs.")
    parser.add_argument("--input", default="sample_data/executive_scorecard.csv")
    args = parser.parse_args()
    for metrics in build_trend(load_scorecard(args.input)):
        print(" | ".join(f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}" for k, v in metrics.items()))

if __name__ == "__main__":
    main()
