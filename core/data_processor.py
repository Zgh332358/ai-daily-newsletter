"""数据处理模块：去重、过滤、清洗"""
import re
from datetime import datetime, timedelta
from typing import List, Dict
from config.settings import Settings
from utils.logger import get_logger

logger = get_logger(__name__)


class DataProcessor:
    """数据处理器"""

    def __init__(self):
        self.days_to_keep = Settings.get_report_window_days()
        self.max_items = Settings.MAX_ITEMS_TO_AI
        self.summary_max_length = Settings.SUMMARY_MAX_LENGTH

    def deduplicate(self, items: List[Dict]) -> List[Dict]:
        """
        根据链接去重

        Args:
            items: 原始条目列表

        Returns:
            去重后的条目列表
        """
        seen_links = set()
        unique_items = []

        for item in items:
            link = item.get('link', '')
            if link and link not in seen_links:
                seen_links.add(link)
                unique_items.append(item)

        logger.info(f"去重: {len(items)} -> {len(unique_items)} 条")
        return unique_items

    def filter_by_date(self, items: List[Dict]) -> List[Dict]:
        """
        按发布时间过滤（保留最近 N 天的内容）

        Args:
            items: 条目列表

        Returns:
            过滤后的条目列表
        """
        from datetime import timezone
        now = datetime.now(timezone.utc)
        time_limit = now - timedelta(days=self.days_to_keep)

        filtered_items = []
        for item in items:
            pub_date_str = item.get('pub_date')

            # 如果没有日期，默认保留
            if not pub_date_str:
                filtered_items.append(item)
                continue

            try:
                # 尝试多种日期格式解析
                pub_date = self._parse_date(pub_date_str)

                if pub_date and pub_date >= time_limit:
                    # 格式化日期字符串
                    item['pub_date'] = pub_date.strftime('%Y-%m-%d')
                    filtered_items.append(item)

            except Exception as e:
                logger.warning(f"日期解析失败 '{pub_date_str}': {str(e)}")
                # 解析失败也保留
                filtered_items.append(item)

        logger.info(f"时间过滤: {len(items)} -> {len(filtered_items)} 条 (保留 {self.days_to_keep} 天内)")
        return filtered_items

    def _parse_date(self, date_str: str) -> datetime:
        """
        解析多种日期格式

        Args:
            date_str: 日期字符串

        Returns:
            datetime 对象
        """
        from dateutil import parser
        try:
            return parser.parse(date_str)
        except:
            return None

    def clean_text(self, text: str) -> str:
        """
        清洗文本：去除 HTML 标签、多余空白

        Args:
            text: 原始文本

        Returns:
            清洗后的文本
        """
        if not text:
            return ""

        # 去除 HTML 标签
        text = re.sub(r'<[^>]+>', '', text)

        # 去除多余空白和换行
        text = re.sub(r'\s+', ' ', text)

        # 去除首尾空白
        text = text.strip()

        return text

    def truncate_summary(self, summary: str) -> str:
        """
        截断摘要到指定长度

        Args:
            summary: 原始摘要

        Returns:
            截断后的摘要
        """
        summary = self.clean_text(summary)

        if len(summary) > self.summary_max_length:
            return summary[:self.summary_max_length] + "..."

        return summary

    def process_items(self, items: List[Dict]) -> List[Dict]:
        """
        完整处理流程：去重 -> 时间过滤 -> 数据清洗 -> 限量

        Args:
            items: 原始条目列表

        Returns:
            处理后的条目列表
        """
        logger.info(f"开始数据处理: {len(items)} 条原始数据")

        # 1. 去重
        items = self.deduplicate(items)

        # 2. 时间过滤
        items = self.filter_by_date(items)

        # 3. 数据清洗
        for item in items:
            item['title'] = self.clean_text(item.get('title', ''))
            item['summary'] = self.truncate_summary(item.get('summary', ''))

        # 4. 限量（防止 AI 输入过长）
        if len(items) > self.max_items:
            logger.info(f"限量处理: {len(items)} -> {self.max_items} 条")
            items = self._limit_with_source_mix(items)

        logger.info(f"✓ 数据处理完成: {len(items)} 条有效数据")
        return items

    def _is_x_item(self, item: Dict) -> bool:
        source = str(item.get("source", "")).lower()
        return source.startswith("x.com/")

    def _limit_with_source_mix(self, items: List[Dict]) -> List[Dict]:
        """Apply source-mix quota before sending items to AI."""
        if not getattr(Settings, "SOURCE_MIX_ENABLED", True):
            return items[:self.max_items]

        x_items = [it for it in items if self._is_x_item(it)]
        rss_items = [it for it in items if not self._is_x_item(it)]

        if not x_items or not rss_items:
            return items[:self.max_items]

        ratio = float(getattr(Settings, "SOURCE_MIX_X_RATIO", 0.35))
        ratio = max(0.0, min(1.0, ratio))
        min_x = int(getattr(Settings, "SOURCE_MIX_MIN_X", 0))
        min_x = max(0, min(self.max_items, min_x))

        target_x = int(round(self.max_items * ratio))
        target_x = max(min_x, target_x)
        target_x = min(target_x, len(x_items), self.max_items)
        target_rss = self.max_items - target_x

        if len(rss_items) < target_rss:
            target_rss = len(rss_items)
            target_x = min(len(x_items), self.max_items - target_rss)

        selected_rss = rss_items[:target_rss]
        selected_x = x_items[:target_x]

        mixed: List[Dict] = []
        r_idx = 0
        x_idx = 0
        while r_idx < len(selected_rss) or x_idx < len(selected_x):
            if r_idx < len(selected_rss):
                mixed.append(selected_rss[r_idx])
                r_idx += 1
            if x_idx < len(selected_x):
                mixed.append(selected_x[x_idx])
                x_idx += 1

        logger.info(
            f"来源混合: RSS {len(selected_rss)} + X {len(selected_x)} = {len(mixed)} 条 (ratio={ratio:.2f})"
        )
        return mixed[:self.max_items]

    def to_csv_text(self, items: List[Dict]) -> str:
        """
        将数据转换为 CSV 格式文本（供 AI 分析）

        Args:
            items: 条目列表

        Returns:
            CSV 格式文本
        """
        if not items:
            return ""

        # 表头
        headers = ['title', 'link', 'summary', 'pub_date', 'category']
        csv_lines = [','.join(headers)]

        # 数据行
        for item in items:
            row = [
                f'"{self._escape_csv(item.get("title", ""))}"',
                f'"{item.get("link", "")}"',
                f'"{self._escape_csv(item.get("summary", ""))}"',
                f'"{item.get("pub_date", "")}"',
                '"News/Tools"'
            ]
            csv_lines.append(','.join(row))

        return '\n'.join(csv_lines)

    def _escape_csv(self, text: str) -> str:
        """CSV 转义（处理引号）"""
        return text.replace('"', '""')
