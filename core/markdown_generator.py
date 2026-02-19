"""Markdown file generator."""
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from config.settings import Settings
from utils.logger import get_logger

logger = get_logger(__name__)


class MarkdownGenerator:
    """Generate newsletter markdown files."""

    def __init__(self):
        self.output_dir = Settings.OUTPUT_DIR
        self.bilingual_output = getattr(Settings, "NEWSLETTER_BILINGUAL", True)
        self.filename_template = getattr(Settings, "OUTPUT_FILENAME_TEMPLATE", "ai_newsletter_{date}.md")
        self.report_title = getattr(Settings, "get_report_title", lambda: "AI 科技日报 / AI Tech Newsletter")()
        self.report_mode = getattr(Settings, "get_report_mode", lambda: "daily")()
        self.report_days = getattr(Settings, "get_report_window_days", lambda: 2)()
        Settings.ensure_output_dir()

    def generate(self, items: List[Dict], stats: Dict = None) -> Path:
        """Generate markdown file and return the output path."""
        if not items:
            logger.warning("No items to generate markdown")
            return None

        today = datetime.now().strftime("%Y-%m-%d")
        filename = self.filename_template.format(date=today)
        filepath = self.output_dir / filename

        markdown_content = self._build_content(items, stats)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown_content)

        logger.info(f"Markdown generated: {filepath}")
        return filepath

    def _build_content(self, items: List[Dict], stats: Dict = None) -> str:
        """Build markdown content body."""
        lines = []

        lines.append(f"# {self.report_title}")
        lines.append(f"## {datetime.now().strftime('%Y-%m-%d')}\n")

        if stats:
            lines.append("---\n")
            lines.append("### 本次统计 / Stats")
            lines.append(f"- RSS sources: {stats.get('total_sources', 0)}")
            if "rss_items" in stats:
                lines.append(f"- RSS fetched: {stats.get('rss_items', 0)}")
            if stats.get("x_users"):
                lines.append(f"- X users: {stats.get('x_users', 0)}")
            if stats.get("x_items"):
                lines.append(f"- X fetched: {stats.get('x_items', 0)}")
            lines.append(f"- Raw items: {stats.get('raw_items', 0)}")
            lines.append(f"- Filtered items: {stats.get('filtered_items', 0)}")
            lines.append(f"- Report mode: {self.report_mode}")
            lines.append(f"- Report window(days): {self.report_days}")
            lines.append(f"- AI selected: {len(items)}\n")

        lines.append("---\n")

        grouped = self._group_by_category(items)
        for category, category_items in grouped.items():
            lines.append(f"## {category}\n")
            for idx, item in enumerate(category_items, 1):
                lines.append(self._format_item(idx, item))

        lines.append("\n---\n")
        lines.append(f"*Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
        lines.append("*Powered by Claude Code*")
        return "\n".join(lines)

    def _group_by_category(self, items: List[Dict]) -> Dict[str, List[Dict]]:
        """Group items by category while preserving insertion order."""
        grouped: Dict[str, List[Dict]] = {}
        for item in items:
            category = (item.get("category") or "Other").strip() or "Other"
            grouped.setdefault(category, []).append(item)
        return grouped

    def _format_item(self, index: int, item: Dict) -> str:
        """Format one newsletter item."""
        title = (item.get("title") or "No title").strip()
        url = item.get("url", "")

        if self.bilingual_output:
            title_zh = (item.get("title_zh") or title).strip()
            title_en = (item.get("title_en") or title).strip()
            lines = [
                f"### {index}. {title_zh}\n",
                f"**原文:** {title_en}\n",
                f"[阅读原文 / Source]({url})\n",
            ]
            return "\n".join(lines)

        lines = [
            f"### {index}. {title}\n",
            f"[阅读原文 / Source]({url})\n",
        ]
        return "\n".join(lines)

    def generate_simple(self, items: List[Dict]) -> str:
        """Generate a compact markdown preview."""
        lines = [f"# AI 日报 ({datetime.now().strftime('%Y-%m-%d')})\n"]

        for idx, item in enumerate(items, 1):
            lines.append(f"{idx}. **{item.get('title')}**")
            lines.append(f"   {item.get('url')}\n")

        return "\n".join(lines)
