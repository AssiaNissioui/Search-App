"""
Scraper for jumia.ma.

Jumia's storefront (same template across all their country sites) lists
products as <article class="prd _fb col c-prd"> cards, each containing
a name, a price, and a link. If Jumia changes their markup, this is the
one place to fix it.

NOTE: run this with a real internet connection. Selectors below are
based on Jumia's known storefront structure — if a search returns
nothing, open the search page in a browser, inspect a product card,
and adjust the selectors marked below.
"""

from bs4 import BeautifulSoup
from .base import Scraper, Product


class JumiaScraper(Scraper):
    store_name = "Jumia.ma"
    search_url = "https://www.jumia.ma/catalog/"

    def search(self, query: str, max_results: int = 12) -> list[Product]:
        html = self.fetch_html(self.search_url, params={"q": query})
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # Jumia product cards
        cards = soup.select("article.prd")
        for card in cards[:max_results]:
            name_tag = card.select_one("div.name, h3.name")
            price_tag = card.select_one("div.prc")
            link_tag = card.select_one("a.core")
            image_tag = card.select_one("img")

            if not (name_tag and price_tag and link_tag):
                continue

            url = link_tag.get("href", "")
            if url and not url.startswith("http"):
                url = "https://www.jumia.ma" + url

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
