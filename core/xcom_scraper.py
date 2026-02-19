"""X.com 抓取模块（DrissionPage）

说明：
- 这是“直抓 x.com 网页”的方案，不依赖 RSSHub/Nitter。
- X 的页面结构和反爬策略会变化，建议把它作为可选增强：失败时不影响日报生成。
"""

from __future__ import annotations

import time
import sys
from pathlib import Path
from typing import Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import Settings
from utils.logger import get_logger

logger = get_logger(__name__)


class XComScraper:
    """使用 DrissionPage 抓取公开的 X.com 推文（不保证长期稳定）"""

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
        proxy_url: Optional[str] = None,
    ):
        self.base_url = (base_url or Settings.X_BASE_URL).rstrip("/")
        self.timeout = int(timeout or Settings.X_PAGE_TIMEOUT)
        self.scroll_times = int(Settings.X_SCROLL_TIMES)
        self._proxy_url = proxy_url

        self.page = None
        self._init_browser()

    def _init_browser(self) -> None:
        try:
            from DrissionPage import ChromiumPage, ChromiumOptions
        except Exception as e:  # ImportError / other
            raise ImportError(
                "未安装 DrissionPage，无法启用 X.com 抓取。请运行 `setup_twitter_scraper.bat` 或 `pip install DrissionPage`。"
            ) from e

        proxy_url = self._proxy_url
        if proxy_url is None and Settings.is_x_proxy_enabled():
            proxy_url = Settings.get_http_proxy_url()
            if proxy_url is None and Settings.USE_PROXY:
                logger.warning("X.com 抓取已启用代理，但代理不可用，将尝试直连。")

        if proxy_url:
            opts = ChromiumOptions()
            try:
                opts.set_proxy(proxy_url)
                logger.info(f"X.com 抓取使用代理: {proxy_url}")
            except Exception:
                logger.warning("设置浏览器代理失败，将尝试直连。")
                opts = ChromiumOptions()
            self.page = ChromiumPage(opts)
        else:
            self.page = ChromiumPage()

    def close(self) -> None:
        if self.page:
            try:
                self.page.quit()
            finally:
                self.page = None

    def scrape_multiple_users(self, usernames: List[str], max_tweets_per_user: int = 5) -> List[Dict]:
        all_tweets: List[Dict] = []

        for username in usernames:
            username = (username or "").strip().lstrip("@")
            if not username:
                continue

            try:
                tweets = self.scrape_user_tweets(username, max_tweets=max_tweets_per_user)
                all_tweets.extend(tweets)
            except Exception as e:
                logger.warning(f"X.com 抓取失败 @{username}: {str(e)[:160]}")
            finally:
                time.sleep(2)

        return all_tweets

    def scrape_user_tweets(self, username: str, max_tweets: int = 5) -> List[Dict]:
        if not self.page:
            self._init_browser()

        max_tweets = max(0, int(max_tweets))
        if max_tweets <= 0:
            return []

        url = f"{self.base_url}/{username}"
        logger.info(f"正在访问 X: {url}")

        self.page.get(url, timeout=self.timeout)
        time.sleep(6)  # 等待内容渲染（经验值，过短容易抓不到 tweetText）

        tweets: List[Dict] = []
        seen_links = set()

        def extract_once() -> None:
            try:
                articles = self.page.eles("xpath://article")
            except Exception:
                articles = []

            for art in articles:
                if len(tweets) >= max_tweets:
                    return

                tweet = self._extract_tweet_from_article(art, username=username)
                if not tweet:
                    continue

                link = tweet.get("link") or ""
                if link and link in seen_links:
                    continue
                if link:
                    seen_links.add(link)

                tweets.append(tweet)

        extract_once()

        for _ in range(max(0, int(self.scroll_times))):
            if len(tweets) >= max_tweets:
                break
            self._scroll_to_bottom()
            time.sleep(2)
            extract_once()

        logger.info(f"✓ X.com 提取 @{username}: {len(tweets)} 条")
        return tweets

    def _scroll_to_bottom(self) -> None:
        try:
            self.page.run_js("window.scrollTo(0, document.body.scrollHeight);")
        except Exception:
            # 滚动失败不致命
            return

    def _extract_tweet_from_article(self, article, username: str) -> Optional[Dict]:
        try:
            # 1) 文本
            text_parts = []
            try:
                text_eles = article.eles('xpath:.//*[@data-testid="tweetText"]')
            except Exception:
                text_eles = []

            for el in text_eles:
                try:
                    t = (el.text or "").strip()
                except Exception:
                    t = ""
                if not t:
                    continue
                if t in text_parts:
                    continue
                text_parts.append(t)

            text = "\n".join(text_parts).strip()
            if not text:
                return None

            # 2) 时间
            pub_date = ""
            try:
                time_el = article.ele("xpath:.//time")
                if time_el:
                    pub_date = time_el.attr("datetime") or ""
            except Exception:
                pub_date = ""

            # 3) 链接（状态页）
            link = ""
            try:
                link_el = article.ele('xpath:.//a[contains(@href,"/status/")]')
                if link_el:
                    href = link_el.attr("href") or ""
                    if href.startswith("/"):
                        link = f"{self.base_url}{href}"
                    else:
                        link = href
            except Exception:
                link = ""

            if not link:
                return None

            # 4) 标题（短标题）
            title_text = text.replace("\n", " ").strip()
            title = title_text[:100] + ("..." if len(title_text) > 100 else "")

            return {
                "title": title or "无标题",
                "summary": text,
                "link": link,
                "pub_date": pub_date,
                "author": username,
                "source": f"x.com/{username}",
            }
        except Exception:
            return None


if __name__ == "__main__":
    # 快速手动测试（不依赖 .env 中的 AI 配置）
    users = Settings.X_USERS or ["sama", "karpathy", "AnthropicAI"]
    scraper = XComScraper()
    try:
        items = scraper.scrape_multiple_users(users, max_tweets_per_user=min(3, Settings.X_MAX_TWEETS_PER_USER))
        print(f"\n抓取完成：{len(items)} 条")
        for i, it in enumerate(items[:10], 1):
            print(f"\n{i}. {it.get('author')} | {it.get('pub_date')}")
            print(it.get("title"))
            print(it.get("link"))
    finally:
        scraper.close()
