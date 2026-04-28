# Walkthrough - AI Personalization Engine (LeadPilot)

The AI Personalization Engine converts raw lead data into high-converting, human-like outreach emails. It uses OpenAI to generate tailored messages that highlight specific opportunities for each business.

## Setup

1. **API Key**: Create a `.env` file in the project root and add your OpenAI API Key:
   ```env
   OPENAI_API_KEY=your_actual_key_here
   ```

2. **Status Dependency**: This module only processes leads that have the status **"ready"**. Ensure you have run the Scoring Engine (`app/scoring/lead_score.py`) first.

## How it Works

### 1. Filtering
The engine specifically queries the database for high-priority prospects:
```sql
SELECT * FROM leads WHERE status = 'ready'
```

### 2. Prompting
For each lead, it constructs a prompt that provides context on:
- What the business does (Niche)
- Where they are located (Location)
- What is missing (e.g., "no website yet")

### 3. Generation
The AI generates a natural, non-spammy email under 120 words with a soft call to action.

## Usage

Run the generator to produce a list of outreach-ready emails:

```python
from app.ai.generator import generate_emails

# Generates emails for up to 10 'ready' leads
emails = generate_emails()

for email in emails:
    print(f"To: Lead {email['lead_id']}")
    print(f"Subject: {email['subject']}")
    print(f"Body: {email['message']}")
```

## Integration Tip
You can feed the output of `generate_emails()` directly into an email sending service (like SendGrid or SMTP) to automate your outreach pipeline.
