import re
import time
import random
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from app.db.database import get_leads_without_email, update_lead_email

# Common contact page path patterns to check
CONTACT_PAGE_PATHS = [
    "/contact", "/contact-us", "/contact_us",
    "/about", "/about-us", "/reach-us",
    "/get-in-touch", "/enquiry", "/support"
]

# Regex pattern to match valid email addresses
EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)

# Headers to mimic a real browser visit
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _is_valid_email(email: str) -> bool:
    """
    Filters out false positives — image filenames, placeholder strings, etc.
    """
    email = email.lower()
    junk_domains = {"example.com", "yourdomain.com", "domain.com", "test.com", "email.com"}
    junk_extensions = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js"}

    # Reject if the local part looks like a file extension match
    if any(email.endswith(ext) for ext in junk_extensions):
        return False

    # Reject known placeholder domains
    domain = email.split("@")[-1] if "@" in email else ""
    if domain in junk_domains:
        return False

    # Reject very short or malformed emails
    if len(email) < 6:
        return False

    return True


def _fetch_html(url: str, timeout: int = 8) -> str | None:
    """Safely fetches page HTML. Returns None on any error."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        if response.status_code == 200:
            return response.text
    except Exception:
        pass
    return None


def _extract_emails_from_html(html: str) -> list:
    """
    Extracts all valid email addresses from raw HTML.
    Checks both visible text and mailto: href attributes.
    """
    soup = BeautifulSoup(html, "html.parser")
    found = set()

    # 1. Extract from mailto: links (most reliable)
    for tag in soup.find_all("a", href=True):
        href = tag["href"]
        if href.startswith("mailto:"):
            email = href[7:].split("?")[0].strip().lower()
            if EMAIL_PATTERN.match(email) and _is_valid_email(email):
                found.add(email)

    # 2. Extract from visible text using regex
    text = soup.get_text(separator=" ")
    matches = EMAIL_PATTERN.findall(text)
    for email in matches:
        email = email.lower().strip(".,;:\"'")
        if _is_valid_email(email):
            found.add(email)

    return list(found)


def _build_contact_urls(base_url: str) -> list:
    """Builds a list of candidate contact page URLs to check."""
    parsed = urlparse(base_url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    return [urljoin(base, path) for path in CONTACT_PAGE_PATHS]


def find_email_for_lead(lead: dict) -> str | None:
    """
    Attempts to find an email address for a single lead by:
    1. Scraping the homepage
    2. Checking common contact page URLs

    Returns the first valid email found, or None.
    """
    website = lead.get("website", "").strip()
    name = lead.get("name", "Unknown")

    if not website or website.lower() in ["n/a", "", "none"]:
        return None

    # Ensure the URL has a scheme
    if not website.startswith("http"):
        website = "https://" + website

    # Step 1: Scrape homepage
    print(f"  → Checking homepage: {website}")
    html = _fetch_html(website)
    if html:
        emails = _extract_emails_from_html(html)
        if emails:
            print(f"  ✅ Found on homepage: {emails[0]}")
            return emails[0]

    # Step 2: Check contact pages
    contact_urls = _build_contact_urls(website)
    for url in contact_urls:
        html = _fetch_html(url, timeout=6)
        if html:
            emails = _extract_emails_from_html(html)
            if emails:
                print(f"  ✅ Found on contact page ({url}): {emails[0]}")
                return emails[0]
        time.sleep(random.uniform(0.5, 1.2))  # Polite delay between page requests

    print(f"  ⚠️  No email found for: {name}")
    return None


def find_emails(limit: int = 50) -> list:
    """
    Main function. Fetches leads without emails, attempts to find them,
    and updates the database.

    Returns a list of dicts: [{"lead_id": ..., "name": ..., "email": ...}]
    """
    leads = get_leads_without_email(limit=limit)

    if not leads:
        print("[Email Finder] No leads found that need email discovery.")
        return []

    print(f"[Email Finder] Processing {len(leads)} leads with websites but no email...")
    results = []

    for lead in leads:
        lead_id = lead.get("id")
        name = lead.get("name")
        print(f"\n[{lead_id}] Scanning: {name}")

        email = find_email_for_lead(lead)

        if email:
            update_lead_email(lead_id, email)
            results.append({
                "lead_id": lead_id,
                "name": name,
                "email": email
            })

        # Polite delay between different businesses
        time.sleep(random.uniform(1.5, 3.0))

    found_count = len(results)
    print(f"\n[Email Finder] Done. Found emails for {found_count}/{len(leads)} leads.")
    return results


if __name__ == "__main__":
    results = find_emails(limit=10)
    print("\n--- Email Finder Results ---")
    for r in results:
        print(f"ID: {r['lead_id']} | {r['name']} | {r['email']}")
