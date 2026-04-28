# Walkthrough - Email Finder Module (LeadPilot)

The Email Finder is the bridge between scraping and outreach. It solves the
"Email Gap" problem by visiting each lead's own website and extracting contact
email addresses automatically.

## How it Works

```
Lead with website URL
        ↓
Fetch Homepage HTML
        ↓
  Email found? ──→ YES ──→ Save to DB → Done
        ↓ NO
Check /contact, /about, /reach-us... (one by one)
        ↓
  Email found? ──→ YES ──→ Save to DB → Done
        ↓ NO
Log "no email found" → Move to next lead
```

## Usage

### Standalone (test on existing DB leads)
```bash
python app/scraper/email_finder.py
```

### As part of pipeline
It runs automatically as Step 3 when you call `main.py`:
```bash
python app/main.py --niche "restaurants" --location "Bangalore" --limit 10
```

## What It Scans

| Priority | Method | How |
| :--- | :--- | :--- |
| 1st | `mailto:` links | `<a href="mailto:info@business.com">` |
| 2nd | Visible text regex | Finds `email@domain.com` patterns in page content |
| 3rd | Contact page paths | Checks `/contact`, `/about`, `/reach-us`, etc. |

## Validation Filters

To avoid storing junk like `image@2x.png` or `info@example.com`:
- Rejects image file extensions (`.png`, `.jpg`, `.svg`, `.css`, `.js`)
- Rejects placeholder domains (`example.com`, `yourdomain.com`, `test.com`)
- Rejects anything shorter than 6 characters

## Database Impact

When an email is found, it is written directly to `leads.email` for that lead.
This means the outreach mailer will now find a valid recipient and send the email.

## Limitations

- Cannot find emails hidden behind contact forms (no form submission).
- Blocked by websites with aggressive bot protection (Cloudflare, etc.).
- Does not yet support Hunter.io API (can be added as a Phase 3 upgrade).
