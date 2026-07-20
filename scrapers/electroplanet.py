"""
Scraper for electroplanet.ma.

Electroplanet's markup is less uniform than Jumia's and can change
between redesigns, so this scraper tries a few common selector
patterns before giving up on a card. If searches come back empty,
open a search results page, right-click a product card -> Inspect,
and update SELECTORS below to match what you see.
"""

from bs4 import BeautifulSoup
from .base import Scraper, Product


class ElectroplanetScraper(Scraper):
    store_name = "Electroplanet"
    search_url = "https://www.electroplanet.ma/catalogsearch/result/"

    # Candidate selectors, tried in order, so small markup changes
    # don't break the whole scraper.
    CARD_SELECTORS = ["li.product-item", "div.product-item-info"]
    NAME_SELECTORS = ["a.product-item-link", "h2.product-name", ".product-item-name"]
    PRICE_SELECTORS = ["span.price", ".price-wrapper .price"]

    def _first_match(self, node, selectors):
        for sel in selectors:
            found = node.select_one(sel)
            if found:
                return found
        return None

    def search(self, query: str, max_results: int = 12) -> list[Product]:
        html = self.fetch_html(self.search_url, params={"q": query})
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        products = []
        cards = []
        for sel in self.CARD_SELECTORS:
            cards = soup.select(sel)
            if cards:
                break

        for card in cards[:max_results]:
            name_tag = self._first_match(card, self.NAME_SELECTORS)
            price_tag = self._first_match(card, self.PRICE_SELECTORS)
            link_tag = card.select_one("a")
            image_tag = card.select_one("img")

            if not (name_tag and price_tag):
                continue

            url = link_tag.get("href", "") if link_tag else ""
            image = ""
            if image_tag:
                image = image_tag.get("data-src") or image_tag.get("src") or ""

            price_text = price_tag.get_text(strip=True)
            products.append(
                Product(
                    title=name_tag.get_text(strip=True),
                    price=self.parse_price(price_text),
                    raw_price_text=price_text,
                    url=url,
                    image=image,
                    store=self.store_name,
                )
            )
        return products
