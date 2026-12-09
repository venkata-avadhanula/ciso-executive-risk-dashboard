# Executive cybersecurity scorecard data dictionary

All rows in executive_scorecard.csv are fictional demonstration data.

| Field | Definition |
|---|---|
| period | Reporting period in YYYY-MM format |
| assets_total | Total in-scope assets |
| business_critical_assets | In-scope assets designated business-critical |
| open_critical | Open critical-severity vulnerability findings |
| kev_open | Open critical findings mapped to the CISA Known Exploited Vulnerabilities catalogue |
| overdue_findings | Open critical findings past the approved remediation due date |
| business_critical_open | Business-critical assets with at least one open critical finding; count assets, not findings |
| sla_met | Remediation items meeting the defined SLA in the reporting cohort |
| sla_total | Total remediation items in the same SLA cohort |

## Calculated KPIs

- SLA compliance = sla_met / sla_total × 100.
- KEV per 100 assets = kev_open / assets_total × 100.
- Business-critical exposure = business_critical_open / business_critical_assets × 100.
- Exposure Pressure Index (0–100) weights KEV concentration 30%, overdue concentration 25%, business-critical exposure 25%, and SLA miss rate 20%. Concentration ratios are capped at 100% before weighting.

The index is an explainable portfolio trend indicator only. It is not a probability of compromise, inherent-risk score, regulatory rating, or universal benchmark. Weights and denominator choices are illustrative and require organizational approval and calibration. Do not compare organizations with different scopes or definitions.

## Data quality and governance

Use consistent reporting cut-offs, severity definitions, SLA cohorts, asset inventory reconciliation, deduplication, and business-critical classification. This starter schema assumes KEV and overdue counts are subsets of open critical findings. Validate CISA KEV mapping and catalogue freshness. Keep asset identifiers and confidential source records out of public sample data.

Run with: python executive_scorecard.py
