"""辅助函数"""
import re
from typing import Dict, List


def validate_url(url: str) -> bool:
    """
    验证 URL 格式

    Args:
        url: URL 字符串

    Returns:
        是否为有效 URL
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)

    return url_pattern.match(url) is not None


def group_by_category(items: List[Dict]) -> Dict[str, List[Dict]]:
    """
    按分类分组

    Args:
        items: 条目列表

    Returns:
        分类字典
    """
    grouped = {}
    for item in items:
        category = item.get('category', 'Other')
        if category not in grouped:
            grouped[category] = []
        grouped[category].append(item)

    return grouped


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断文本

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 后缀

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix
