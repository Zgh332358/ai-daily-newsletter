"""测试 RSS 源是否可用，并生成 Markdown 报告（不包含 X.com 直抓）"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import feedparser
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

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


@dataclass
class SourceResult:
    category: str
    url: str
    final_url: str = ""
    status: str = "FAIL"  # OK/WARN/EMPTY/FAIL
    http_status: Optional[int] = None
    content_type: str = ""
    bytes_len: int = 0
    fetch_ms: int = 0
    parse_ms: int = 0
    feed_title: str = ""
    feed_version: str = ""
    entries: int = 0
    bozo: bool = False
    bozo_exception: str = ""
    error: str = ""


def _short(text: str, limit: int = 120) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def load_sources(config_path: Path) -> Dict[str, List[str]]:
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    # fallback to code config
    from config.rss_sources import load_rss_sources  # lazy import

    return load_rss_sources()


def test_one_source(
    category: str,
    url: str,
    timeout: int,
    proxies: Optional[Dict[str, str]],
) -> SourceResult:
    start = time.perf_counter()
    result = SourceResult(category=category, url=url)

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.8",
    }

    try:
        resp = requests.get(url, headers=headers, proxies=proxies, timeout=timeout)
        result.fetch_ms = int((time.perf_counter() - start) * 1000)
        result.http_status = resp.status_code
        result.final_url = resp.url or ""
        result.content_type = resp.headers.get("content-type", "") or ""
        content = resp.content or b""
        result.bytes_len = len(content)

        parse_start = time.perf_counter()
        feed = feedparser.parse(content)
        result.parse_ms = int((time.perf_counter() - parse_start) * 1000)

        result.feed_title = (feed.feed.get("title") or "").strip()
        result.feed_version = getattr(feed, "version", "") or ""
        result.entries = len(getattr(feed, "entries", []) or [])
        result.bozo = bool(getattr(feed, "bozo", False))
        if result.bozo:
            result.bozo_exception = _short(str(getattr(feed, "bozo_exception", "") or ""), 160)

        if resp.status_code != 200:
            result.status = "FAIL"
            result.error = f"HTTP {resp.status_code}"
            return result

        if result.entries > 0:
            result.status = "WARN" if result.bozo else "OK"
            return result

        # HTTP 200 but empty feed
        result.status = "EMPTY" if not result.bozo else "WARN"
        if result.bozo and not result.bozo_exception:
            result.bozo_exception = "bozo=True"
        return result

    except Exception as e:
        result.fetch_ms = int((time.perf_counter() - start) * 1000)
        result.status = "FAIL"
        result.error = _short(f"{type(e).__name__}: {e}", 200)
        return result


def build_report(
    sources: Dict[str, List[str]],
    results: List[SourceResult],
    config_path: Path,
    proxies: Optional[Dict[str, str]],
    timeout: int,
    workers: int,
) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    proxy_str = proxies.get("http") if proxies else "（未使用）"

    def count_status(items: List[SourceResult]) -> Dict[str, int]:
        counts = {"OK": 0, "WARN": 0, "EMPTY": 0, "FAIL": 0}
        for r in items:
            counts[r.status] = counts.get(r.status, 0) + 1
        return counts

    total_counts = count_status(results)
    total_sources = len(results)

    lines: List[str] = []
    lines.append("# RSS 源测试报告（不含 X.com 直抓）")
    lines.append("")
    lines.append(f"- 测试时间：{now}")
    lines.append(f"- 配置文件：`{config_path.as_posix()}`")
    lines.append(f"- 代理：{proxy_str}")
    lines.append(f"- 超时：{timeout}s")
    lines.append(f"- 并发：{workers}")
    lines.append("")
    lines.append("## 总览")
    lines.append("")
    lines.append(f"- 总源数：{total_sources}")
    lines.append(f"- OK：{total_counts['OK']}")
    lines.append(f"- WARN：{total_counts['WARN']}（可用但有解析警告/格式不规范）")
    lines.append(f"- EMPTY：{total_counts['EMPTY']}（可访问但无条目）")
    lines.append(f"- FAIL：{total_counts['FAIL']}（不可用/超时/非 200）")
    lines.append("")

    lines.append("## 分类汇总")
    lines.append("")
    lines.append("| 分类 | 总数 | OK | WARN | EMPTY | FAIL |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for category, urls in sources.items():
        cat_results = [r for r in results if r.category == category]
        c = count_status(cat_results)
        lines.append(f"| `{category}` | {len(urls)} | {c['OK']} | {c['WARN']} | {c['EMPTY']} | {c['FAIL']} |")

    lines.append("")
    lines.append("## 明细")
    lines.append("")

    by_category = {}
    for r in results:
        by_category.setdefault(r.category, []).append(r)

    order = ["ai_news", "llm_companies", "opensource", "tools", "twitter"]
    sorted_categories = [c for c in order if c in by_category] + [c for c in by_category if c not in order]

    for category in sorted_categories:
        items = by_category[category]
        lines.append(f"### `{category}`（{len(items)}）")
        lines.append("")

        # Keep a stable ordering: FAIL first, then WARN, EMPTY, OK
        priority = {"FAIL": 0, "WARN": 1, "EMPTY": 2, "OK": 3}
        items_sorted = sorted(items, key=lambda r: (priority.get(r.status, 99), r.fetch_ms, r.url))

        for r in items_sorted:
            http = f"HTTP {r.http_status}" if r.http_status is not None else "HTTP ?"
            title = f"《{_short(r.feed_title, 60)}》" if r.feed_title else ""
            extras = []
            if r.entries:
                extras.append(f"{r.entries} 条")
            extras.append(f"{r.fetch_ms}ms")
            if r.bozo_exception:
                extras.append(f"bozo: {r.bozo_exception}")
            if r.error and r.status == "FAIL":
                extras.append(r.error)

            extra_str = " | ".join(extras)
            lines.append(f"- [{r.status}] {http} {title} {r.url}")
            if extra_str:
                lines.append(f"  - {extra_str}")

        lines.append("")

    lines.append("## 备注")
    lines.append("")
    lines.append("- 本报告仅测试 RSS/Atom 抓取链路，不包含 `x.com` 的 DrissionPage 直抓。")
    lines.append("- 如果你要单独验证 X 抓取：运行 `python core/xcom_scraper.py`。")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="测试 RSS 源并生成 Markdown 报告")
    parser.add_argument("--config", default="config/rss_sources.json", help="RSS 源 JSON 配置路径")
    parser.add_argument("--timeout", type=int, default=15, help="单个源请求超时（秒）")
    parser.add_argument("--workers", type=int, default=8, help="并发数")
    parser.add_argument("--no-proxy", action="store_true", help="禁用代理（即使 .env 开启了 USE_PROXY）")
    parser.add_argument("--output", default="", help="报告输出路径（默认写入 output/ 目录）")
    args = parser.parse_args()

    config_path = Path(args.config)
    sources = load_sources(config_path)

    proxies = None if args.no_proxy else Settings.get_proxies()

    # Flatten tasks
    tasks: List[Tuple[str, str]] = []
    for category, urls in sources.items():
        if not urls:
            continue
        for url in urls:
            tasks.append((category, url))

    print("=" * 70)
    print("RSS 源测试（不含 X.com 直抓）")
    print("=" * 70)
    print(f"配置: {config_path}")
    print(f"代理: {proxies.get('http') if proxies else '未使用'}")
    print(f"总计: {len(tasks)} 个源\n")

    results: List[SourceResult] = []
    with ThreadPoolExecutor(max_workers=max(1, int(args.workers))) as executor:
        futures = [
            executor.submit(test_one_source, category, url, int(args.timeout), proxies)
            for category, url in tasks
        ]

        for fut in as_completed(futures):
            r = fut.result()
            results.append(r)
            print(f"[{r.status}] {r.category} {r.url}")

    # Write report
    Settings.ensure_output_dir()
    if args.output:
        report_path = Path(args.output)
    else:
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        report_path = Settings.OUTPUT_DIR / f"rss_sources_report_{stamp}.md"

    report_text = build_report(
        sources=sources,
        results=results,
        config_path=config_path,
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
