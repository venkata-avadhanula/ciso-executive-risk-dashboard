"""Separate scan-modality coverage calculations for executive reporting.

Each method is measured against the same in-scope asset denominator. Counts
may overlap: an asset can be represented by multiple scanning methods.
"""
from __future__ import annotations


def calculate_scan_coverage(
    assets_total: float,
    cloud_agent_assets: float,
    authenticated_scan_assets: float,
    unauthenticated_scan_assets: float,
) -> dict[str, float]:
    """Validate modality counts and return counts plus percentages.

    The three modality populations are intentionally not summed because they
    are not assumed to be mutually exclusive.
    """
    if assets_total <= 0:
        raise ValueError("assets_total must be greater than zero.")

    values = {
        "cloud_agent_assets": cloud_agent_assets,
        "authenticated_scan_assets": authenticated_scan_assets,
        "unauthenticated_scan_assets": unauthenticated_scan_assets,
    }
    result: dict[str, float] = {}
    for name, count in values.items():
        if count < 0 or count > assets_total:
            raise ValueError(f"{name} must be between 0 and assets_total.")
        result[name] = float(count)
        prefix = name.removesuffix("_assets")
        result[f"{prefix}_coverage_pct"] = float(count) / float(assets_total) * 100
    return result
