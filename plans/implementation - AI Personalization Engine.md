# Implementation Plan - AI Personalization Engine (LeadPilot)

## 1. Module Structure
- File: `app/ai/generator.py`
- Configuration: `.env` for OpenAI API Key
- Dependencies: `openai`, `python-dotenv`, `app/db/database.py`

## 2. Lead Selection
- Fetches leads from the database where `status = "ready"`.
- This ensures only HIGH priority leads are processed for AI generation.

## 3. AI Generation Logic
- **API**: OpenAI Chat Completion (gpt-4o-mini or gpt-3.5-turbo).
- **Prompt Engineering**:
    - **System Role**: B2B outreach expert.
    - **Context**: Business name, niche, location, and website presence.
    - **Constraints**:
        - Under 120 words.
        - Human-like, natural tone.
        - Specific observation (e.g., "noticed you don't have a website yet").
        - Soft Call to Action (CTA).
        - No hype or generic filler.

## 4. Output Structure
Each generation produces:
- `lead_id`: To map back to the database.
- `subject`: A catchy, personalized subject line.
- `message`: The personalized email body.

## 5. Error Handling & Stability
- Graceful handling of API timeouts or missing keys.
- Input validation to ensure data is present before calling the API.
- Returns an empty list if no "ready" leads are found.
