"""
Base classes shared by every store scraper.

Design: each store gets its own class that inherits from Scraper and
implements `search()`. This keeps scraping logic isolated per-site, so
when a store changes its HTML, you only touch one file.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import requests


@dataclass
class Product:
    """A single product result, normalized across all stores."""
    title: str
    price: float                # always in MAD, numeric, for sorting/comparison
    currency: str = "MAD"
    url: str = ""
    image: str = ""
    store: str = ""
    in_stock: bool = True
    raw_price_text: str = ""    # original price string, kept for display/debug

    def to_dict(self):
        return {
            "title": self.title,
            "price": self.price,
            "currency": self.currency,
            "url": self.url,
            "image": self.image,
            "store": self.store,
            "in_stock": self.in_stock,
        }


class Scraper(ABC):
    """
    Abstract base for a single-store scraper.

    Subclasses must set `store_name` and implement `search()`.
    `fetch_html()` is shared so every scraper behaves the same way on
    the network (timeout, headers, error handling).
    """

    store_name: str = "Unknown Store"
    request_timeout: int = 10

    # A believable browser User-Agent. Some Moroccan e-commerce sites
    # block requests that don't look like a real browser.
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "fr-FR,fr;q=0.9,ar;q=0.8,en;q=0.7",
    }

    def fetch_html(self, url: str, params: dict | None = None) -> str | None:
        try:
            resp = requests.get(
                url, headers=self.headers, params=params,
                timeout=self.request_timeout
            )
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as exc:
            print(f"[{self.store_name}] fetch failed: {exc}")
            return None

    @staticmethod
    def parse_price(text: str) -> float:
        """Turn '12 990,00 DH' / '12,990 MAD' / '12990.00 dh' into 12990.0"""
        if not text:
            return 0.0
        cleaned = (
            text.replace("\xa0", "")
            .replace(" ", "")
            .replace("DH", "")
            .replace("Dh", "")
            .replace("MAD", "")
            .replace(",", "")
        )
        # keep only digits and one decimal point
        digits = "".join(ch for ch in cleaned if ch.isdigit() or ch == ".")
        try:
            return float(digits) if digits else 0.0
        except ValueError:
            return 0.0

    @abstractmethod
    def search(self, query: str, max_results: int = 12) -> list[Product]:
        """Return a list of Product objects matching the query."""
        raise NotImplementedError
