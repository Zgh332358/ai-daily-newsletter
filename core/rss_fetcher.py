"""RSS feed fetching utilities."""

from __future__ import annotations

import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Tuple

import feedparser
import requests

from config.settings import Settings
from utils.logger import get_logger

logger = get_logger(__name__)


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0 Safari/537.36"
)


class RSSFetcher:
    """Fetch RSS/Atom feeds with explicit timeouts and concurrency."""

    def __init__(self, batch_size: int = Settings.RSS_BATCH_SIZE):
        self.batch_size = max(1, int(batch_size))
        self.timeout_s = int(getattr(Settings, "RSS_TIMEOUT", 30))
        self.max_retries = int(getattr(Settings, "MAX_RETRIES", 3))
        self._default_proxies = Settings.get_proxies()

    def _request(self, url: str, proxies: Optional[Dict[str, str]]) -> Tuple[bytes, str]:
        headers = {
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.8",
        }
        timeout = (7, self.timeout_s)
        resp = requests.get(url, headers=headers, proxies=proxies, timeout=timeout)
        resp.raise_for_status()
        return resp.content or b"", resp.url or url

    def fetch_single_feed(self, url: str, retries: int = 0) -> List[Dict]:
        """Fetch one feed and return normalized entry dicts."""
        start = time.perf_counter()
        proxies = self._default_proxies

        last_err = ""
        for attempt in range(max(0, retries), self.max_retries + 1):
            try:
                logger.info(f"Fetching: {url} (attempt {attempt + 1}/{self.max_retries + 1})")
                content, _final_url = self._request(url, proxies)

                feed = feedparser.parse(content)
                if getattr(feed, "bozo", False):
                    logger.warning(f"Feed parse warning {url}: {getattr(feed, 'bozo_exception', '')}")

                items: List[Dict] = []
                for entry in getattr(feed, "entries", []) or []:
                    item = self._parse_entry(entry, url)
                    if item:
                        items.append(item)

                elapsed_ms = int((time.perf_counter() - start) * 1000)
                logger.info(f"OK {url}: {len(items)} entries in {elapsed_ms}ms")
                return items

            except Exception as e:
                last_err = f"{type(e).__name__}: {e}"

                # If proxy is flaky, fall back to direct once.
                if proxies is not None and attempt == 0:
                    proxies = None
                else:
                    proxies = self._default_proxies

                if attempt >= self.max_retries:
                    elapsed_ms = int((time.perf_counter() - start) * 1000)
                    logger.warning(f"FAIL {url} after {elapsed_ms}ms: {last_err}")
                    return []

                time.sleep(0.4 * (attempt + 1))

        logger.warning(f"FAIL {url}: {last_err}")
        return []

    def _parse_entry(self, entry, source_url: str) -> Optional[Dict]:
        try:
            return {
                "title": entry.get("title", "无标题"),
                "link": entry.get("link") or entry.get("guid") or entry.get("id", ""),
                "summary": entry.get("summary")
                or entry.get("description")
                or (entry.get("content", [{}])[0].get("value", "") if entry.get("content") else ""),
                "pub_date": entry.get("published") or entry.get("updated") or entry.get("pubDate", ""),
                "source": source_url,
                "author": entry.get("author", ""),
            }
        except Exception as e:
            logger.debug(f"Entry parse failed: {e}")
            return None

    async def fetch_feeds_async(self, urls: List[str]) -> List[Dict]:
        """Fetch many feeds concurrently."""
        if not urls:
            return []

        all_items: List[Dict] = []
        loop = asyncio.get_running_loop()

        with ThreadPoolExecutor(max_workers=self.batch_size) as executor:
            tasks = [loop.run_in_executor(executor, self.fetch_single_feed, url) for url in urls]
            completed = 0
            total = len(tasks)

            for fut in asyncio.as_completed(tasks):
                items = await fut
                all_items.extend(items)
                completed += 1
                if completed % 5 == 0 or completed == total:
                    logger.info(f"RSS progress: {completed}/{total} sources")

        logger.info(f"Total fetched: {len(all_items)} items from {len(urls)} sources")
        return all_items

    def fetch_feeds(self, urls: List[str]) -> List[Dict]:
        """Sync wrapper for batch fetching."""
        return asyncio.run(self.fetch_feeds_async(urls))
