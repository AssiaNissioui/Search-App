"""
Central switches for the app.

DEMO_MODE = True   -> uses MockScraper (no internet needed, always works,
                       good for previewing the site right away).
DEMO_MODE = False  -> uses the real scrapers (Jumia, Electroplanet, ...).
                       Requires the machine running this to have real
                       internet access, and the selectors in scrapers/
                       to be up to date with the live sites.

Flip this once you've checked the real scrapers work on your machine.
"""

DEMO_MODE = True

# Base "average" prices per store, only used by MockScraper in demo mode
# to generate believable numbers.
DEMO_STORE_BASE_PRICES = {
    "Jumia.ma": 6500,
    "Electroplanet": 7200,
    "Ebay.ma": 6900,
}
