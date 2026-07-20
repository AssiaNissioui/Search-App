"""
MockScraper: generates realistic-looking demo data instead of hitting
the network. Used when DEMO_MODE is on (config.py) so the site is
fully browsable before you've verified the real scrapers against a
live internet connection.

GenericMagentoScraper: many Moroccan electronics retailers run on
Magento, which shares a common product-grid markup. Instead of writing
one class per store, this one class can serve several stores just by
passing a different base_url + store_name — a good example of reusing
the same class through composition instead of copy-pasting scrapers.
"""

import random
from bs4 import BeautifulSoup
from .base import Scraper, Product


class MockScraper(Scraper):
    """Fabricates plausible listings so the UI works without internet."""

    def __init__(self, store_name: str, base_price: float):
        self.store_name = store_name
        self._base_price = base_price

    def search(self, query: str, max_results: int = 12) -> list[Product]:
        results = []
        brands = ["HP", "Dell", "Lenovo", "Asus", "Acer", "MSI"]
        for i in range(min(max_results, 5)):
            brand = random.choice(brands)
            variance = random.uniform(0.85, 1.2)
            price = round(self._base_price * variance, -1)
            results.append(
                Product(
                    title=f"{brand} {query.title()} - {random.choice(['i5 8Go','i7 16Go','Ryzen 5 8Go'])}",
                    price=price,
                    raw_price_text=f"{price:,.0f} DH",
                    url="#",
                    image="",
                    store=self.store_name,
                    in_stock=random.random() > 0.15,
                )
            )
        return results


class GenericMagentoScraper(Scraper):
    """
    Reusable scraper for any Magento-based storefront. Configure it
    per-store instead of subclassing:

        electroplus = GenericMagentoScraper(
            store_name="Electroplus.ma",
            search_url="https://www.electroplus.ma/catalogsearch/result/",
        )
    """

    def __init__(self, store_name: str, search_url: str):
        self.store_name = store_name
        self.search_url = search_url

    def search(self, query: str, max_results: int = 12) -> list[Product]:
        html = self.fetch_html(self.search_url, params={"q": query})
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        products = []
        cards = soup.select("li.product-item") or soup.select("div.product-item-info")

        for card in cards[:max_results]:
            name_tag = card.select_one("a.product-item-link") or card.select_one(".product-item-name")
            price_tag = card.select_one("span.price")
            link_tag = card.select_one("a")
            image_tag = card.select_one("img")

            if not (name_tag and price_tag):
                continue

            price_text = price_tag.get_text(strip=True)
            products.append(
                Product(
                    title=name_tag.get_text(strip=True),
                    price=self.parse_price(price_text),
                    raw_price_text=price_text,
                    url=link_tag.get("href", "") if link_tag else "",
                    image=(image_tag.get("data-src") or image_tag.get("src") or "") if image_tag else "",
                    store=self.store_name,
                )
            )
        return products
