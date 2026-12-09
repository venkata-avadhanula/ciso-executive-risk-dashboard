# Executive Cybersecurity Scorecard

A repeatable KPI calculation layer for the CISO dashboard.

## Executive dimensions
1. Exposure trend: open critical findings and KEV-associated critical findings.
2. Remediation discipline: overdue critical findings and SLA compliance.
3. Business impact context: business-critical assets with open critical findings.
4. Portfolio indicator: transparent Exposure Pressure Index trend.

## Design principles
- Separate observed source metrics from calculated indicators.
- Report absolute counts alongside percentages and denominators.
- Avoid adding overlapping populations together.
- Count business-critical assets affected, not vulnerability findings.
- Treat the composite index as a directional portfolio signal, never an automated risk decision.

## Run and test
python executive_scorecard.py
python -m unittest discover -s tests -v

The default input is synthetic sample_data/executive_scorecard.csv. Use --input path/to/approved_metrics.csv for another sanitized dataset. The schema assumes KEV and overdue counts are subsets of open critical findings; adjust validation if enterprise definitions differ.

## Production integration backlog
- Connect approved CMDB, vulnerability, KEV, and remediation workflow exports.
- Define asset identity resolution and deduplication rules.
- Establish accountable data-quality owners and metric sign-off.
- Add aging bands, internet exposure, exploit availability, and service dependency context only when reliable source fields exist.
- Add thresholds only after leadership approves risk appetite and methodology.
