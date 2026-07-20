"""
SearchEngine ties the scrapers together: it fans a query out to every
configured store at once (threads, since each scraper is mostly
waiting on a network request), collects whatever comes back, and
returns one sorted, comparable list.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed

import config
from scrapers import JumiaScraper, ElectroplanetScraper, MockScraper, GenericMagentoScraper


class SearchEngine:
    def __init__(self):
        self.scrapers = self._build_scrapers()

    def _build_scrapers(self):
        if config.DEMO_MODE:
            return [
                MockScraper("Jumia.ma", config.DEMO_STORE_BASE_PRICES["Jumia.ma"]),
                MockScraper("Electroplanet", config.DEMO_STORE_BASE_PRICES["Electroplanet"]),
                MockScraper("Ebay.ma", config.DEMO_STORE_BASE_PRICES["Ebay.ma"]),
            ]

        # Live mode: real scrapers. Add more Moroccan stores here as
        # you confirm their selectors work — GenericMagentoScraper
        # covers any store built on Magento with one line each.
        return [
            JumiaScraper(),
            ElectroplanetScraper(),
            GenericMagentoScraper(
                store_name="Ebay.ma",
                search_url="https://www.ebay.ma/catalogsearch/result/",
            ),
        ]

    def search(self, query: str, max_per_store: int = 12) -> list[dict]:
        all_products = []
        with ThreadPoolExecutor(max_workers=len(self.scrapers) or 1) as pool:
            futures = {
                pool.submit(s.search, query, max_per_store): s.store_name
                for s in self.scrapers
            }
            for future in as_completed(futures):
                store = futures[future]
                try:
                    results = future.result()
                    all_products.extend(results)
                except Exception as exc:
                    print(f"[{store}] scraper crashed: {exc}")

        # Drop zero-price junk, then cheapest first.
        all_products = [p for p in all_products if p.price > 0]
        all_products.sort(key=lambda p: p.price)
        return [p.to_dict() for p in all_products]
