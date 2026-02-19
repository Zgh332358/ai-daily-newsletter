"""测试 X/Twitter RSS 源（RSSHub / Nitter），生成 Markdown 报告。

说明：
- 这里只测试“RSS/Atom”抓取链路，不包含 `x.com` 的 DrissionPage 直抓。
- RSSHub 公共实例近期常见 503：`Twitter API is not configured`（实例侧未配置）。

用法示例：
    python tests/test_x_rss_sources.py
    python tests/test_x_rss_sources.py --timeout 20 --workers 10
    python tests/test_x_rss_sources.py --no-proxy
"""

from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from typing import Dict, Iterable, List, Optional, Tuple
from urllib.parse import urlparse

import feedparser
import requests

from config.settings import Settings

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0 Safari/537.36"
)

RSSHUB_INSTANCES = [
    "https://rsshub.app",
    "https://rss.rssforever.com",
    "https://rsshub.rssforever.com",
    "https://rsshub.feeded.xyz",
    "https://rsshub.ktachibana.party",
    "https://rsshub.liumingye.cn",
]

NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
    "https://nitter.cz",
    "https://nitter.it",
    "https://nitter.unixfox.eu",
    "https://nitter.1d4.us",
    "https://nitter.kavin.rocks",
    "https://nitter.fdn.fr",
    "https://nitter.namazso.eu",
]


@dataclass
class XSource:
    kind: str  # rsshub/nitter
    base: str
    username: str
    url: str


@dataclass
class TestResult:
    kind: str
    base: str
    username: str
    url: str

    status: str = "FAIL"  # OK/WARN/EMPTY/FAIL
    http_status: Optional[int] = None
    content_type: str = ""
    final_url: str = ""
    bytes_len: int = 0
    fetch_ms: int = 0
    parse_ms: int = 0
    entries: int = 0
    feed_title: str = ""
    bozo: bool = False
    bozo_exception: str = ""
    error: str = ""


def _short(text: str, limit: int = 180) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def _domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return url


def get_project_usernames() -> List[str]:
    """从项目默认 twitter 源里提取用户名（RSSHub URL）。"""
    try:
        from config.rss_sources import TWITTER_RSS_SOURCES  # type: ignore
    except Exception:
        return Settings.X_USERS or []

    usernames: List[str] = []
    for url in TWITTER_RSS_SOURCES:
        # e.g. https://rsshub.app/twitter/user/sama
        parts = str(url).rstrip("/").split("/")
        if not parts:
            continue
        username = parts[-1].strip().lstrip("@")
        if not username:
            continue
        if username in usernames:
            continue
        usernames.append(username)
    return usernames


def build_sources(usernames: List[str], enable_rsshub: bool, enable_nitter: bool) -> List[XSource]:
    sources: List[XSource] = []

    if enable_rsshub:
        for base in RSSHUB_INSTANCES:
            base = base.rstrip("/")
            for u in usernames:
                sources.append(XSource(kind="rsshub", base=base, username=u, url=f"{base}/twitter/user/{u}"))

    if enable_nitter:
        for base in NITTER_INSTANCES:
            base = base.rstrip("/")
            for u in usernames:
                sources.append(XSource(kind="nitter", base=base, username=u, url=f"{base}/{u}/rss"))

    return sources


def test_one(source: XSource, timeout: int, proxies: Optional[Dict[str, str]]) -> TestResult:
    start = time.perf_counter()
    res = TestResult(kind=source.kind, base=_domain(source.base), username=source.username, url=source.url)

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.8",
    }

    try:
        r = requests.get(source.url, headers=headers, proxies=proxies, timeout=timeout)
        res.fetch_ms = int((time.perf_counter() - start) * 1000)
        res.http_status = r.status_code
        res.final_url = r.url or ""
        res.content_type = r.headers.get("content-type", "") or ""
        body = r.content or b""
        res.bytes_len = len(body)

        # 快速识别常见错误页面（RSSHub 503 / Cloudflare 验证）
        text_head = ""
        try:
            text_head = (r.text or "")[:250]
        except Exception:
            text_head = ""

        if r.status_code != 200:
            res.status = "FAIL"
            if "Twitter API is not configured" in text_head or "ConfigNotFoundError" in text_head:
                res.error = "Twitter API is not configured (RSSHub instance)"
            else:
                res.error = f"HTTP {r.status_code}"
            return res

        parse_start = time.perf_counter()
        feed = feedparser.parse(body)
        res.parse_ms = int((time.perf_counter() - parse_start) * 1000)

        res.entries = len(getattr(feed, "entries", []) or [])
        res.feed_title = (feed.feed.get("title") or "").strip() if hasattr(feed, "feed") else ""
        res.bozo = bool(getattr(feed, "bozo", False))
        if res.bozo:
            res.bozo_exception = _short(str(getattr(feed, "bozo_exception", "") or ""), 200)

        # 如果返回 HTML 且没有条目，基本可以判为失败（例如验证页）
        if ("text/html" in res.content_type.lower()) and res.entries == 0:
            res.status = "FAIL"
            if "not a bot" in text_head.lower():
                res.error = "Bot-check page (HTML)"
            else:
                res.error = "HTML response (not a feed)"
            return res

        if res.entries > 0:
            res.status = "WARN" if res.bozo else "OK"
            return res

        res.status = "EMPTY" if not res.bozo else "WARN"
        return res

    except Exception as e:
        res.fetch_ms = int((time.perf_counter() - start) * 1000)
        res.status = "FAIL"
        res.error = _short(f"{type(e).__name__}: {e}", 220)
        return res


def _count_status(items: Iterable[TestResult]) -> Dict[str, int]:
    counts = {"OK": 0, "WARN": 0, "EMPTY": 0, "FAIL": 0}
    for it in items:
        counts[it.status] = counts.get(it.status, 0) + 1
    return counts


def render_report(
    usernames: List[str],
    results: List[TestResult],
    proxies: Optional[Dict[str, str]],
    timeout: int,
    workers: int,
) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    proxy_str = proxies.get("http") if proxies else "（未使用）"

    total = _count_status(results)
    lines: List[str] = []
    lines.append("# X/Twitter RSS 源测试报告（RSSHub / Nitter）")
    lines.append("")
    lines.append(f"- 测试时间：{now}")
    lines.append(f"- 代理：{proxy_str}")
    lines.append(f"- 超时：{timeout}s")
    lines.append(f"- 并发：{workers}")
    lines.append(f"- 用户数：{len(usernames)}（{', '.join(usernames)}）")
    lines.append("")
    lines.append("## 总览")
    lines.append("")
    lines.append(f"- 总 URL 数：{len(results)}")
    lines.append(f"- OK：{total['OK']}")
    lines.append(f"- WARN：{total['WARN']}（可用但解析警告/格式不规范）")
    lines.append(f"- EMPTY：{total['EMPTY']}（可访问但无条目）")
    lines.append(f"- FAIL：{total['FAIL']}（不可用/超时/非 200/验证页）")
    lines.append("")

    # group by kind+base
    groups: Dict[Tuple[str, str], List[TestResult]] = {}
    for r in results:
        groups.setdefault((r.kind, r.base), []).append(r)

    lines.append("## 实例汇总")
    lines.append("")
    lines.append("| 类型 | 实例 | 总数 | OK | WARN | EMPTY | FAIL |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for (kind, base), items in sorted(groups.items(), key=lambda x: (x[0][0], x[0][1])):
        c = _count_status(items)
        lines.append(f"| `{kind}` | `{base}` | {len(items)} | {c['OK']} | {c['WARN']} | {c['EMPTY']} | {c['FAIL']} |")

    lines.append("")
    lines.append("## 明细（失败优先）")
    lines.append("")

    priority = {"FAIL": 0, "WARN": 1, "EMPTY": 2, "OK": 3}
    results_sorted = sorted(results, key=lambda r: (priority.get(r.status, 99), r.kind, r.base, r.username))

    for r in results_sorted:
        http = f"HTTP {r.http_status}" if r.http_status is not None else "HTTP ?"
        feed_title = f"《{_short(r.feed_title, 60)}》" if r.feed_title else ""

        extras = []
        if r.entries:
            extras.append(f"{r.entries} 条")
        extras.append(f"{r.fetch_ms}ms")
        if r.bozo_exception:
            extras.append(f"bozo: {r.bozo_exception}")
        if r.error:
            extras.append(r.error)

        lines.append(f"- [{r.status}] `{r.kind}` `{r.base}` @{r.username} {http} {feed_title} {r.url}")
        if extras:
            lines.append(f"  - {' | '.join(extras)}")

    lines.append("")
    lines.append("## 备注")
    lines.append("")
    lines.append("- 本报告测试的是 RSS/Atom。项目里直抓 X 的方案请运行：`python core/xcom_scraper.py`。")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="测试 X/Twitter RSS（RSSHub/Nitter）并生成 Markdown 报告")
    parser.add_argument("--timeout", type=int, default=15, help="单个 URL 请求超时（秒）")
    parser.add_argument("--workers", type=int, default=10, help="并发数")
    parser.add_argument("--no-proxy", action="store_true", help="禁用代理（即使 .env 开启 USE_PROXY）")
    parser.add_argument("--users", default="", help="用户名列表（逗号分隔，不带@）。默认从项目配置提取。")
    parser.add_argument("--only", default="", choices=["", "rsshub", "nitter"], help="仅测试某一类")
    parser.add_argument("--output", default="", help="报告输出路径（默认写入 output/ 目录）")
    args = parser.parse_args()

    if args.users.strip():
        usernames = [u.strip().lstrip("@") for u in args.users.split(",") if u.strip()]
    else:
        usernames = get_project_usernames()

    if not usernames:
        print("未找到任何用户名可测试。请使用 --users 指定。")
        return 2

    enable_rsshub = args.only in ("", "rsshub")
    enable_nitter = args.only in ("", "nitter")

    proxies = None if args.no_proxy else Settings.get_proxies()
    sources = build_sources(usernames, enable_rsshub=enable_rsshub, enable_nitter=enable_nitter)

    print("=" * 70)
    print("X/Twitter RSS 测试（RSSHub / Nitter）")
    print("=" * 70)
    print(f"代理: {proxies.get('http') if proxies else '未使用'}")
    print(f"用户数: {len(usernames)}")
    print(f"URL 数: {len(sources)}\n")

    results: List[TestResult] = []
    with ThreadPoolExecutor(max_workers=max(1, int(args.workers))) as executor:
        futures = [executor.submit(test_one, s, int(args.timeout), proxies) for s in sources]
        for fut in as_completed(futures):
            r = fut.result()
            results.append(r)
            print(f"[{r.status}] {r.kind}:{r.base} @{r.username} {r.url}")

    Settings.ensure_output_dir()
    if args.output:
        report_path = Path(args.output)
    else:
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        report_path = Settings.OUTPUT_DIR / f"x_rss_sources_report_{stamp}.md"

    report_text = render_report(
        usernames=usernames,
        results=results,
        proxies=proxies,
        timeout=int(args.timeout),
        workers=int(args.workers),
    )
    report_path.write_text(report_text, encoding="utf-8")

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)
    print(f"报告已生成: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

