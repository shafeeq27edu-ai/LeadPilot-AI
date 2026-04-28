# Walkthrough - Lead Scoring Engine (LeadPilot)

The Lead Scoring Engine is the intelligence layer that prioritizes business leads. It analyzes the data collected by the scraper and determines which prospects are the most valuable for outreach.

## Scoring Logic

The engine uses a point-based system:

| Factor | Condition | Impact |
| :--- | :--- | :--- |
| **Website** | Missing | **+50** |
| **Website** | Suspicious / Short | **+10** |
| **Phone** | Present | **+10** |
| **Phone** | Missing | **-10** |
| **Address** | Missing | **-5** |

## Priority Classification

| Score Range | Priority | Status Update |
| :--- | :--- | :--- |
| **60+** | **HIGH** | `ready` |
| **30 - 59** | **MEDIUM** | `pending` |
| **< 30** | **LOW** | `pending` |

## Usage

To process and score all leads currently in your database, simply call the `score_leads` function:

```python
from app.scoring.lead_score import score_leads

# Scores leads and updates the database automatically
scored_leads = score_leads()

for lead in scored_leads:
    print(f"Business: {lead['name']} | Priority: {lead['priority']}")
```

## Database Impact
When `score_leads()` is executed:
1. The `score` column in the `leads` table is updated with the calculated value.
2. The `status` column is updated to either `ready` (for HIGH priority) or `pending`.

This ensures that your outreach pipeline only targets high-quality leads.
