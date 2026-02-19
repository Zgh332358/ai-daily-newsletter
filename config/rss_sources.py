"""RSS 订阅源配置 - 专注 AI/大模型/开源项目

支持两种配置方式：
1. 外部 JSON 文件：创建 config/rss_sources.json（优先使用）
2. 代码配置：下方的 Python 字典（默认配置）

如果存在 rss_sources.json，会自动读取；否则使用代码中的默认配置。
详细说明见：rss_sources_guide.md
"""

import json
from pathlib import Path

# ========== AI 新闻与资讯 ==========
AI_NEWS_SOURCES = [
    # 国际 AI 专业媒体
    "https://venturebeat.com/category/ai/feed/",  # VentureBeat AI
    "https://the-decoder.com/feed/",  # The Decoder - AI 专业媒体
    "https://lastweekin.ai/feed",  # Last Week in AI
    "https://www.latent.space/feed",  # Latent Space - AI 工程播客
    "https://www.technologyreview.com/feed/",  # MIT Technology Review

    # AI 标签的通用科技媒体
    "https://www.wired.com/feed/tag/ai/latest/rss",  # Wired AI
    "https://techcrunch.com/category/artificial-intelligence/feed/",  # TechCrunch AI

    # 中文 AI 媒体
    "https://www.qbitai.com/feed",  # 量子位
    "https://www.jiqizhixin.com/rss",  # 机器之心
    "https://36kr.com/feed/tag/ai",  # 36氪 AI
    "https://www.leiphone.com/feed",  # 雷锋网（AI 科技评论）
    "https://www.infoq.cn/feed/topic/ai",  # InfoQ AI
]

# ========== 大模型公司官方博客 ==========
LLM_COMPANY_BLOGS = [
    "https://openai.com/news/rss.xml",  # OpenAI
    "http://googleaiblog.blogspot.com/atom.xml",  # Google AI Blog
    "https://www.anthropic.com/news/rss.xml",  # Anthropic (如果有)
    # 注意：很多公司没有 RSS，需要用其他方式获取
]

# ========== AI 开源项目与技术博客 ==========
AI_OPENSOURCE_SOURCES = [
    # AI 框架和平台
    "https://huggingface.co/blog/feed.xml",  # HuggingFace
    "https://blog.langchain.dev/rss/",  # LangChain

    # AI/ML Reddit 社区
    "https://www.reddit.com/r/LocalLLaMA/.rss",  # 本地 LLM
    "https://www.reddit.com/r/MachineLearning/.rss",  # 机器学习
    "https://www.reddit.com/r/ArtificialIntelligence/.rss",  # AI 通用
    "https://www.reddit.com/r/MLOps/.rss",  # MLOps
    "https://www.reddit.com/r/LangChain/.rss",  # LangChain

    # 个人技术博客（AI 领域专家）
    "https://simonwillison.net/atom/everything/",  # Simon Willison - AI 工具专家
    "https://huyenchip.com/feed",  # Chip Huyen - MLOps 专家
    "https://baoyu.io/feed.xml",  # 宝玉 - AI 翻译与分享

    # 中文技术社区
    "https://segmentfault.com/feeds/tag/ai",  # SegmentFault AI
]

# ========== AI 工具与产品 ==========
AI_TOOLS_SOURCES = [
    "https://www.producthunt.com/feed",  # Product Hunt（需要过滤 AI 相关）
    "https://xiaohu.ai/feed",  # 小虎 AI - AI 工具导航
    "https://github.com/521xueweihan/HelloGitHub/releases.atom",  # HelloGitHub
]

# ========== X/Twitter RSS（AI 领域专家） ==========
# 使用 RSSHub 服务获取 Twitter 内容
# 注意：公共实例可能不稳定，建议自建或使用代理
TWITTER_RSS_SOURCES = [
    # OpenAI 相关
    "https://rsshub.app/twitter/user/sama",  # Sam Altman - OpenAI CEO
    "https://rsshub.app/twitter/user/gdb",  # Greg Brockman - OpenAI President
    "https://rsshub.app/twitter/user/AnthropicAI",  # Anthropic 官方

    # AI 研究领域顶尖学者
    "https://rsshub.app/twitter/user/karpathy",  # Andrej Karpathy - AI 教育者
    "https://rsshub.app/twitter/user/ylecun",  # Yann LeCun - Meta AI 首席科学家
    "https://rsshub.app/twitter/user/goodside",  # Riley Goodside - Prompt Engineering

    # AI 工程与实践
    "https://rsshub.app/twitter/user/simonw",  # Simon Willison - AI 工具专家
    "https://rsshub.app/twitter/user/swyx",  # Swyx - AI Engineering
    "https://rsshub.app/twitter/user/levelsio",  # Pieter Levels - AI 产品

    # AI 投资与趋势
    "https://rsshub.app/twitter/user/naval",  # Naval Ravikant
    "https://rsshub.app/twitter/user/pmarca",  # Marc Andreessen - a16z
    "https://rsshub.app/twitter/user/elonmusk",  # Elon Musk

    # 更多 AI 领域专家（可根据需要添加）
    "https://rsshub.app/twitter/user/thesephist",  # Linus Lee
]

# ========== 合并所有源 ==========
# 默认配置（如果不使用外部 JSON 文件）
RSS_SOURCES = {
    "ai_news": AI_NEWS_SOURCES,
    "llm_companies": LLM_COMPANY_BLOGS,
    "opensource": AI_OPENSOURCE_SOURCES,
    "tools": AI_TOOLS_SOURCES,
    "twitter": TWITTER_RSS_SOURCES,
}


def load_rss_sources():
    """
    加载 RSS 源配置（混合模式）

    优先级：
    1. 如果存在 config/rss_sources.json，从文件读取
    2. 否则使用代码中的默认配置

    Returns:
        dict: RSS 源字典
    """
    json_path = Path(__file__).parent / "rss_sources.json"

    if json_path.exists():
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                sources = json.load(f)
            print(f"✅ 从外部文件加载 RSS 源: {json_path}")
            return sources
        except Exception as e:
            print(f"⚠️ 读取 JSON 文件失败，使用默认配置: {e}")
            return RSS_SOURCES
    else:
        print("ℹ️ 未找到外部配置文件，使用代码中的默认配置")
        return RSS_SOURCES


def get_all_sources():
    """
    返回所有 RSS 源的扁平列表

    Returns:
        list: 所有 RSS 源的 URL 列表
    """
    sources = load_rss_sources()
    all_sources = []
    for category_sources in sources.values():
        all_sources.extend(category_sources)
    return all_sources
