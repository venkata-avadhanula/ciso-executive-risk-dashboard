# Sample data dictionary

The accompanying CSV is fictional and created solely for software demonstration.
All quantities are invented and do not describe an actual organization.

- `period`: monthly reporting period.
- `assets_total`: in-scope asset count.
- `assets_scanned`: aggregate asset count represented in scan results.
- `cloud_agent_assets`: in-scope assets represented by Cloud Agent data.
- `authenticated_scan_assets`: in-scope assets represented by authenticated network scans.
- `unauthenticated_scan_assets`: in-scope assets represented by unauthenticated network scans.
- Scan modality counts can overlap; an asset may appear in multiple methods. Do not add them to calculate unique assets.
- `critical_open`, `high_open`: open findings by severity.
- `past_due`: open findings beyond due date.
- `mttr_days`: supplied mean time to remediate, in days.
- `sla_compliance_pct`: remediation SLA compliance percentage.
- `kev_open`: open findings associated with the CISA KEV catalogue.
