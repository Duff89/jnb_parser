import asyncio
import time

from loguru import logger

from constants import DEFAULT_URLS, MAX_CONCURRENCY, PARSE_DELAY
from core.requests_client import AsyncHttpClient
from core.parser import ProductParser
from utils.flatten_product import flatten_products
from utils.load_list import load_list_from_file
from utils.saver import save_to_csv


def load_urls() -> list[str]:
    try:
        return load_list_from_file("urls.txt")
    except FileNotFoundError:
        logger.warning("urls.txt not found, using default URLs")
        return DEFAULT_URLS


def load_proxies() -> list[str] | None:
    try:
        proxies = load_list_from_file("proxies.txt")
        return proxies if proxies else None
    except FileNotFoundError:
        logger.warning("proxies.txt not found, running without proxies")
        return None


async def run_parser(urls: list[str], proxies: list[str] | None):
    async with AsyncHttpClient(
        proxies=proxies,
        max_concurrency=MAX_CONCURRENCY,
    ) as client:

        parser = ProductParser(
            client=client,
            urls=urls,
            delay=PARSE_DELAY,
        )

        return await parser.parse()


async def main():
    urls = load_urls()
    proxies = load_proxies()

    results = await run_parser(urls, proxies)

    rows = flatten_products(results)
    save_to_csv(rows)

    logger.success(f"Parsing finished. Saved {len(rows)} rows")


if __name__ == "__main__":
    asyncio.run(main())
