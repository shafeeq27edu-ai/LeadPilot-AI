# Implementation Plan - Email Finder Module (LeadPilot)

## 1. Module Structure
- File: `app/scraper/email_finder.py`
- Dependencies: `requests`, `beautifulsoup4`, `app/db/database.py`

## 2. Problem Being Solved
Google Maps does not expose email addresses. Without emails, the outreach mailer
skips 100% of leads. This module bridges that gap by visiting each lead's own website.

## 3. Discovery Strategy (2-Stage)

### Stage 1 — Homepage Scan
- Fetch the lead's main website URL.
- Parse all `<a href="mailto:...">` links (most reliable source).
- Also scan visible page text with email regex for unlisted addresses.

### Stage 2 — Contact Page Hunt
If no email is found on the homepage, the module systematically checks common paths:
- `/contact`, `/contact-us`, `/about`, `/reach-us`, `/get-in-touch`, etc.

## 4. Email Validation Logic
To prevent false positives from image filenames and placeholder domains:
- Rejects emails ending in `.png`, `.jpg`, `.svg`, `.css`, `.js`, etc.
- Rejects known placeholder domains: `example.com`, `yourdomain.com`, `test.com`
- Rejects emails shorter than 6 characters

## 5. Database Integration
- Calls `get_leads_without_email()` to fetch only candidates (have a website, no email yet).
- Calls `update_lead_email()` to write the found email back to the DB immediately.
- Results are ordered by `score DESC` — highest priority leads are discovered first.

## 6. Rate Limiting & Politeness
- 0.5s–1.2s delay between contact page requests (same domain).
- 1.5s–3.0s delay between different business websites.
- 8 second request timeout to avoid hanging on dead sites.
- Realistic browser User-Agent header to avoid being blocked by basic bot filters.

## 7. Pipeline Position
Runs as **Step 3** in `main.py`, between database storage and scoring.
This ensures that by the time scoring and AI generation run, emails are already populated.
If email discovery fails (network error, etc.), the pipeline continues gracefully — it is non-fatal.
