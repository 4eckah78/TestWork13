"""Scraper for http://quotes.toscrape.com"""

import logging
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "http://quotes.toscrape.com"


def parse_quotes_page(url: str) -> List[Dict]:
    """Parse one page of quotes and return list of dicts with author, quote, tags"""
    logger.debug("Requesting page: %s", url)
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    result = []
    quotes = soup.select(".quote")
    for q in quotes:
        text = q.select_one(".text").get_text(strip=True)
        author = q.select_one(".author").get_text(strip=True)
        tag_elems = q.select(".tags .tag")
        tags = [t.get_text(strip=True) for t in tag_elems]
        result.append({"author": author, "quote": text, "tags": tags})
    return result


def iterate_all_quotes(max_pages: int = 0) -> List[Dict]:
    """Iterate pages and collect quotes. If max_pages=0 -> iterate until no 'next' link"""
    collected = []
    url = BASE_URL
    page = 1
    while url:
        logger.info("Parsing page %s: %s", page, url)
        try:
            batch = parse_quotes_page(url)
            collected.extend(batch)
        except Exception as e:
            logger.exception("Error parsing %s: %s", url, e)
            break
        # find next link
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            next_link = soup.select_one("li.next a")
            if next_link and (max_pages == 0 or page < max_pages):
                url = BASE_URL + next_link["href"]
                page += 1
            else:
                break
        except Exception as e:
            logger.exception("Error finding next link: %s", e)
            break
    logger.info("Collected %d quotes", len(collected))
    return collected
