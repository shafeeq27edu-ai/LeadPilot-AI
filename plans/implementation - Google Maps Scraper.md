# Implementation Plan - Google Maps Scraper (LeadPilot)

## 1. Module Structure
- File: `app/scraper/google_maps.py`
- Main Entry Point: `scrape_google_maps(keyword, location, max_results)`

## 2. Extraction Strategy
- **Navigation**: Open Google Maps and search for `{keyword} in {location}`.
- **Scrolling**: Locate the results sidebar (typically a scrollable container with `role="feed"`) and scroll until `max_results` or end of list is reached.
- **Parsing**: 
    - Identify individual listing cards.
    - Extract:
        - `name`: Text from the primary title element.
        - `address`: Text from the address info (often contains a specific icon or class).
        - `phone`: Extract from listing details.
        - `website`: Extract URL from the "Website" button or link.

## 3. Resilience & Performance
- **Human-like behavior**: Random delays between actions.
- **Lazy Loading**: Handle the wait time for new elements to appear after scrolling.
- **Error Handling**: Use try-except blocks for each field to ensure one missing field doesn't crash the scrape.
- **Headless Mode**: Toggleable (defaulting to True for production-like usage, but False is better for debugging).

## 4. Output Format
- List of dictionaries:
  ```python
  [
    {"name": "...", "address": "...", "phone": "...", "website": "..."},
    ...
  ]
  ```

## 5. Dependencies
- `playwright` (sync API)
