# Walkthrough - Google Maps Scraper (LeadPilot)

The Google Maps scraper module is designed to extract local business leads reliably using Playwright.

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install playwright
   playwright install chromium
   ```

2. **Module Location**:
   The code is located at `app/scraper/google_maps.py`.

## Usage

You can import and use the `scrape_google_maps` function in your main application:

```python
from app.scraper.google_maps import scrape_google_maps

# Example: Scrape 20 restaurants in Bangalore
results = scrape_google_maps("restaurants", "Bangalore", 20)

for business in results:
    print(f"Name: {business['name']}")
    print(f"Address: {business['address']}")
    print(f"Phone: {business['phone']}")
    print(f"Website: {business['website']}")
    print("-" * 20)
```

## Key Features

- **Dynamic Scrolling**: Automatically scrolls the results sidebar to load more businesses until the target count is reached.
- **Detailed Extraction**: Clicks on each listing to ensure accurate extraction of address, phone, and website from the details panel.
- **Resilience**: Includes handling for cookie consent dialogs and randomized delays to mimic human behavior.
- **Safe Extraction**: Uses try-except blocks for each field to handle missing data without stopping the process.

## Constraints & Considerations

- **Headless Mode**: Currently set to `headless=True`. For debugging or watching the process, you can change it to `False` in `app/scraper/google_maps.py`.
- **Selectors**: Google Maps frequently updates its DOM. The module uses selectors that are currently common, but may require updates if Google changes its layout significantly.
