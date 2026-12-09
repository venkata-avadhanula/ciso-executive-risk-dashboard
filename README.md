# CISO Executive Risk Dashboard Generator

A beginner-friendly Python portfolio project that turns vulnerability-management metrics from a CSV file into a PowerPoint briefing for security executives.

**Features**
- Calculates asset scan coverage and summarizes critical/high backlog, KEV-associated findings, past-due items, MTTR, and SLA compliance.
- Creates trend charts and a seven-slide PowerPoint briefing.
- Optionally uses the OpenAI Responses API to draft an executive narrative.
- Works without an API key using a local rule-based narrative.
- Includes clearly labelled synthetic demonstration data.

> **Safety and confidentiality:** The sample CSV contains fictional data. Do not upload employer, client, production asset, IP address, hostname, vulnerability, or other confidential information. Use only approved, sanitized data in any real deployment. The generated narrative is a drafting aid, not a risk decision.

## Project structure

```text
ciso-executive-risk-dashboard/
├── generate_deck.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── sample_data/
│   └── vulnerability_metrics.csv
└── output/
    └── (generated PowerPoint and charts; excluded from Git)
```

## 1. Run on macOS

Open Terminal and move into the project folder. Then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python generate_deck.py
```

The PowerPoint is created at `output/ciso_risk_briefing.pptx`.

To force the no-LLM mode:

```bash
python generate_deck.py --no-llm
```

## 2. Enable optional OpenAI narrative generation

The project uses the OpenAI Python SDK and Responses API. You need an API key and API access; a ChatGPT subscription does not automatically include API usage.

1. Copy `.env.example` to `.env`.
2. Add your API key to `.env` as `OPENAI_API_KEY=...`.
3. Keep `.env` private. It is excluded by `.gitignore`.
4. Run `python generate_deck.py`.

You can change `OPENAI_MODEL` in `.env` to a model available to your API account. If the API call fails, the script falls back to a rule-based narrative.

Official API documentation: https://developers.openai.com/api/docs/quickstart

## 3. Input CSV schema

The CSV must contain these columns:

| Column | Meaning |
|---|---|
| `period` | Reporting period, e.g. `2026-06` |
| `assets_total` | Total in-scope assets for the period |
| `assets_scanned` | Assets represented in scan results |
| `cloud_agent_assets` | In-scope assets represented by Cloud Agent data |
| `authenticated_scan_assets` | In-scope assets represented by authenticated network scans |
| `unauthenticated_scan_assets` | In-scope assets represented by unauthenticated network scans |
| `critical_open` | Open critical findings |
| `high_open` | Open high findings |
| `past_due` | Findings past their remediation due date |
| `mttr_days` | Period-level mean time to remediate, in days |
| `sla_compliance_pct` | Remediation SLA compliance percentage, 0–100 |
| `kev_open` | Open findings associated with the CISA KEV catalogue |

The script validates required fields and basic ranges. Scan modality coverage is calculated independently for Cloud Agent, authenticated network scans, and unauthenticated network scans, each using `assets_total` as the denominator. An asset may appear in multiple modality counts, so these counts must not be summed to infer unique assets. It does not validate the accuracy of source-system data, deduplication, asset ownership, or the organization's definitions of MTTR and SLA compliance.

## 4. What the deck contains

1. Title and reporting period
2. Executive snapshot and narrative
3. Critical/high vulnerability backlog trend
4. MTTR, aggregate scan coverage, and SLA trend
5. Separate Cloud Agent, authenticated scan, and unauthenticated scan coverage trend
6. Suggested executive discussion focus
7. Data definitions and limitations


## 5. Before using real data

- Obtain authorization from the data owner and your organization.
- Remove client names, hostnames, IP addresses, usernames, ticket IDs, and sensitive asset details.
- Confirm definitions, reporting cut-off, deduplication, and scope.
- Review every metric and generated sentence with accountable security owners.
- Do not treat the LLM narrative as an approved risk assessment or remediation decision.



## 6. Executive cybersecurity scorecard

The companion scorecard adds a validated KPI layer for:
- CISA KEV-associated critical exposure
- Past-due critical findings
- Remediation SLA compliance
- Business-critical assets with open critical findings
- A transparent Exposure Pressure Index trend

Run the synthetic scorecard and its tests:

```bash
python executive_scorecard.py
python -m unittest discover -s tests -v
```

The Exposure Pressure Index is a directional portfolio indicator with documented weights, not a probability of compromise or a universal risk rating. Its assumptions and data definitions are documented in [docs/EXECUTIVE_SCORECARD.md](docs/EXECUTIVE_SCORECARD.md) and [sample_data/EXECUTIVE_SCORECARD_DATA_DICTIONARY.md](sample_data/EXECUTIVE_SCORECARD_DATA_DICTIONARY.md). All new scorecard rows are fictional demonstration data.

## Portfolio learning objectives

This project demonstrates Python automation, data validation, vulnerability-management KPIs, executive communication, PowerPoint generation, optional LLM integration, and secure handling of API credentials.
