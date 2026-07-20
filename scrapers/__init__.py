from .base import Scraper, Product
from .jumia import JumiaScraper
from .electroplanet import ElectroplanetScraper
from .mock import MockScraper, GenericMagentoScraper

__all__ = [
    "Scraper",
    "Product",
    "JumiaScraper",
    "ElectroplanetScraper",
    "MockScraper",
    "GenericMagentoScraper",
]
