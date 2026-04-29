import time
import random
import logging
from playwright.sync_api import sync_playwright

logger = logging.getLogger(__name__)

def scrape_google_maps(keyword: str, location: str, max_results: int = 50) -> list:
    """
    Scrapes business listings from Google Maps based on a keyword and location.

    Args:
        keyword (str): The business type or name to search for (e.g., 'restaurants').
        location (str): The city or area to search in (e.g., 'Bangalore').
        max_results (int): Maximum number of results to extract. Default is 50.

    Returns:
        list: A list of dictionaries containing business details.
    """
    results = []
    search_query = f"{keyword} in {location}"
    previously_scanned_count = 0

    with sync_playwright() as p:
        # Launch browser — headless=True for production, False for visual debugging
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Navigate to Google Maps
        logger.info(f"Searching for: {search_query}...")
        page.goto("https://www.google.com/maps", wait_until="networkidle")

        # Handle Cookie Consent (common in EU and other regions)
        try:
            consent_btn = page.query_selector('button[aria-label="Accept all"]')
            if consent_btn:
                consent_btn.click()
                time.sleep(1)
        except Exception:
            pass

        # Perform Search
        search_box = page.wait_for_selector("input#searchboxinput")
        search_box.fill(search_query)
        page.keyboard.press("Enter")

        # Wait for results sidebar to load
        try:
            page.wait_for_selector('div[role="feed"]', timeout=10000)
        except Exception:
            logger.warning("Timeout waiting for results feed. Attempting to continue...")

        # Scroll and collect results
        seen_names = set()
        while len(results) < max_results:
            listings = page.query_selector_all('a.hfpxzc')

            if len(listings) == previously_scanned_count:
                # No new listings visible — scroll to load more
                page.mouse.wheel(0, 3000)
                time.sleep(random.uniform(2, 4))

                new_listings = page.query_selector_all('a.hfpxzc')
                if len(new_listings) == len(listings):
                    logger.info("Reached end of results or no more results loading.")
                    break
                listings = new_listings

            for i in range(previously_scanned_count, len(listings)):
                if len(results) >= max_results:
                    break

                listing = listings[i]
                try:
                    listing.hover()
                    name = listing.get_attribute("aria-label")

                    if name:
                        if name in seen_names:
                            continue
                        seen_names.add(name)

                    listing.click()
                    page.wait_for_selector('div.m67qY', timeout=5000)
                    time.sleep(random.uniform(1, 2))

                    address = ""
                    phone = ""
                    website = ""

                    address_el = page.query_selector('button[data-item-id="address"]')
                    if address_el:
                        address = address_el.inner_text().strip()

                    phone_el = page.query_selector('button[data-tooltip="Copy phone number"]')
                    if phone_el:
                        phone = phone_el.inner_text().strip()

                    website_el = page.query_selector('a[data-tooltip="Open website"]')
                    if website_el:
                        website = website_el.get_attribute("href")

                    results.append({
                        "name": name if name else "N/A",
                        "address": address if address else "N/A",
                        "phone": phone if phone else "N/A",
                        "website": website if website else "N/A",
                        "niche": keyword,     # BUG 5 FIX: passed through for DB + AI context
                        "location": location  # BUG 5 FIX: passed through for DB + AI context
                    })

                    logger.info(f"Collected [{len(results)}]: {name}")

                except Exception as e:
                    logger.error(f"Error extracting details for a listing: {e}")
                    continue

            previously_scanned_count = len(listings)

        browser.close()

    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    results = scrape_google_maps("restaurants", "Bangalore", 5)
    logger.info("\n--- Final Results ---")
    for r in results:
        logger.info(r)
