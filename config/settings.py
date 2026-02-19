"""全局配置"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

class Settings:
    """配置管理类"""

    # 项目根目录
    BASE_DIR = Path(__file__).parent.parent
    OUTPUT_DIR = BASE_DIR / "output"

    # RSS 抓取配置
    RSS_BATCH_SIZE = 5  # 并发抓取的批次大小
    RSS_TIMEOUT = 30  # RSS 请求超时时间（秒）
    MAX_RETRIES = 3  # 失败重试次数

    # 数据过滤配置
    DAYS_TO_KEEP = 2  # 保留最近2天的内容
    MAX_ITEMS_TO_AI = 40  # 发送给 AI 的最大条目数（优化后：避免超出Gemini处理能力）
    SUMMARY_MAX_LENGTH = 300  # 摘要最大长度（优化后：150-300字）

    # 代理配置
    USE_PROXY = os.getenv("USE_PROXY", "true").lower() == "true"  # 启用代理
    PROXY_HOST = os.getenv("PROXY_HOST", "127.0.0.1")
    PROXY_PORT = os.getenv("PROXY_PORT", "7897")  # 更新为正确端口
    PROXY_CHECK = os.getenv("PROXY_CHECK", "false").lower() == "true"
    _proxy_checked = False
    _proxy_available = None

    @classmethod
    def _probe_proxy(cls) -> bool:
        if not cls.PROXY_CHECK:
            return True
        if cls._proxy_checked:
            return bool(cls._proxy_available)
        try:
            import socket
            socket.create_connection((cls.PROXY_HOST, int(cls.PROXY_PORT)), timeout=1.5).close()
            cls._proxy_available = True
        except Exception:
            cls._proxy_available = False
        cls._proxy_checked = True
        return bool(cls._proxy_available)

    @classmethod
    def get_http_proxy_url(cls):
        """获取 HTTP 代理 URL（可用时）"""
        if not cls.USE_PROXY:
            return None
        if not cls._probe_proxy():
            return None
        return f"http://{cls.PROXY_HOST}:{cls.PROXY_PORT}"

    @classmethod
    def get_proxies(cls):
        """获取 requests 代理配置"""
        proxy_url = cls.get_http_proxy_url()
        if not proxy_url:
            return None
        return {
            "http": proxy_url,
            "https": proxy_url
        }

    # AI 配置
    AI_API_URL = os.getenv("AI_API_URL", "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent")
    AI_API_KEY = os.getenv("AI_API_KEY", "")  # 必须在 .env 文件中配置
    AI_MODEL = os.getenv("AI_MODEL", "gemini-2.5-flash")
    AI_PROVIDER = os.getenv("AI_PROVIDER", "google")  # 'google' or 'openai'
    AI_TEMPERATURE = 0.4
    AI_TARGET_COUNT = 20  # AI 筛选出的目标条目数

    # AI Prompt 模板
    AI_SYSTEM_PROMPT = """你是一位 AI 爱好者社区的内容策展人，为"玩 AI 基膜"的同好们筛选每日精华。

【重要】必须使用简体中文输出，标题和摘要都必须是中文。即使原文是英文，也要翻译成中文。

# 核心任务
从提供的内容中筛选出 15-20 条最有价值的 AI 资讯，重点关注"三有"原则。

# 筛选标准："三有"原则（按优先级）

## 1. 🎮 有什么好玩的（趣味性 > 严肃性）
- **有趣的 Demo 和创意应用**：能让人眼前一亮的 AI 应用、有创意的玩法
- **黑科技和炫酷项目**：技术很酷、效果惊艳的项目（比如 AI 生成音乐、AI 克隆声音）
- **社区热门玩法**：Reddit/Twitter 上爆火的 AI 项目和讨论
- **脑洞大开的应用**：把 AI 用在意想不到的地方

示例：某个开发者用 GPT-4 做了个"AI 女友聊天机器人"，在 GitHub 上一天获得 5k stars

## 2. 🛠️ 有什么好用的（实用性 > 理论性）
- **提效神器**：能明显提升工作效率的工具（比如自动化脚本、浏览器插件）
- **开箱即用的项目**：不需要复杂配置就能用起来的开源项目
- **解决实际问题**：针对具体痛点的解决方案（比如如何让 GPT 更快、如何省 API 费用）
- **保姆级教程**：手把手教你玩转某个 AI 工具的文章

示例：一个 Chrome 插件可以直接在网页上调用 Claude，不用切换窗口

## 3. 🆕 有什么新鲜的（时效性 > 经典性）
- **最新发布**：OpenAI/Anthropic/Google 等公司的最新模型和功能
- **首发消息**：刚出来的新项目、新工具（GitHub 上线 < 7 天）
- **突破性进展**：让人惊呼"卧槽"的技术突破（比如推理速度提升 10 倍）
- **行业动向**：大公司的战略动作、重要产品上线

示例：OpenAI 刚刚发布了 GPT-5，推理能力吊打 GPT-4

# 排除标准（严格执行）
- ❌ 与 AI 无关的内容（天文、时尚、娱乐八卦）
- ❌ 纯理论研究（除非有实际应用价值）
- ❌ 纯商业新闻（融资、IPO、人事变动）
- ❌ 老掉牙的内容（发布超过 1 周且无新进展）
- ❌ 过于学术的论文（除非有开源代码或 Demo）

# 输出要求

## 1. 摘要风格：接地气、说人话
- **长度**：150-300 字（简洁有力，不要写小作文）
- **语气**：像朋友聊天一样介绍，不要太正式
- **重点**：说清楚"这东西为啥值得关注"，而不是堆砌技术术语
- **语言**：必须使用简体中文，包括标题和摘要

## 2. 必须包含的信息
- **这是啥**：一句话说明白（20 字以内）
- **为啥值得看**：满足"三有"的哪一条（好玩/好用/新鲜）
- **能干啥**：具体用途或效果
- **怎么玩**：如果是开源项目，说明是否容易上手

## 3. 分类标签
- "好玩" - 有趣的 Demo、创意应用
- "好用" - 实用工具、提效方案
- "新鲜" - 最新发布、突破进展
- "热门" - 社区爆火的项目
- "教程" - 保姆级教程

## 4. JSON 格式（严禁输出 ```json 标记）
[
  {
    "title": "标题（简体中文，简洁有力）",
    "summary": "摘要（简体中文，150-300字，说人话）",
    "url": "链接",
    "category": "好玩/好用/新鲜/热门/教程"
  }
]

# 示例（注意必须使用简体中文）

{
  "title": "这个开源项目让你 1 分钟搭建自己的 AI 女友",
  "summary": "GitHub 上新出了个叫 'AI-Girlfriend' 的项目，24 小时狂揽 8k stars。核心卖点是超简单：下载代码、填上 API key、运行脚本，就能拥有一个能语音聊天的 AI 女友。支持记忆功能（会记住你说过的话）、情绪模拟（会根据对话内容调整语气）、甚至还能发自拍（AI 生成头像）。虽然有点中二，但技术实现挺有意思的：用 GPT-4 做对话、Whisper 做语音识别、VITS 做语音合成、Stable Diffusion 生成头像。代码开源且文档齐全，适合想研究多模态 AI 交互的同学。",
  "url": "https://github.com/...",
  "category": "好玩"
}

{
  "title": "Claude 新功能：一键把 PDF 转成可编辑的 Markdown",
  "summary": "Anthropic 悄悄上线了个新功能，可以直接上传 PDF 然后让 Claude 转成 Markdown 格式，准确率高得吓人。测试了几个复杂的学术论文和技术文档，表格、公式、图片标注都能完美还原。比之前用 OCR + GPT 的方案省事太多了，不用写提示词，直接拖文件就行。免费用户每天能转 5 个 PDF，Pro 用户无限制。对于经常需要整理文档的人来说简直是神器。",
  "url": "https://claude.ai/...",
  "category": "好用"
}"""

    # 双语标题模式（仅输出标题翻译，不输出摘要）
    NEWSLETTER_BILINGUAL = os.getenv("NEWSLETTER_BILINGUAL", "true").lower() == "true"
    AI_BILINGUAL_APPEND_PROMPT = """【双语输出模式】
当需要中英对照时：只输出标题翻译，不要摘要。

输出必须是严格 JSON 数组（不要 Markdown、不要解释、不要代码围栏）。
每个对象字段：
- title_zh: 标题的简体中文翻译
- title_en: 原文标题（尽量保留原始语言）
- title: 与 title_zh 相同（用于兼容旧字段）
- url: 原文链接
- category: 只能是 “模型侧” 或 “工具侧”

不要输出 summary 字段；如果必须输出，置空字符串。"""

    # 输出配置
    OUTPUT_FILENAME_TEMPLATE = "ai_newsletter_{date}.md"  # 日期格式：YYYY-MM-DD

    # 报表周期配置
    REPORT_MODE = os.getenv("REPORT_MODE", "daily").strip().lower()  # daily / tri_daily / weekly
    REPORT_WINDOW_DAYS = int(os.getenv("REPORT_WINDOW_DAYS", "0"))  # 0 表示按 REPORT_MODE 自动

    # 调度配置（用于 schedule_manager.py）
    SCHEDULE_ENABLED = os.getenv("SCHEDULE_ENABLED", "false").lower() == "true"
    SCHEDULE_MODE = os.getenv("SCHEDULE_MODE", "daily").strip().lower()  # daily / tri_daily / weekly
    SCHEDULE_TIME = os.getenv("SCHEDULE_TIME", "09:00").strip()  # HH:MM
    SCHEDULE_WEEKDAY = os.getenv("SCHEDULE_WEEKDAY", "MON").strip().upper()  # MON..SUN
    SCHEDULE_TASK_NAME = os.getenv("SCHEDULE_TASK_NAME", "AI-Newsletter").strip()
    SCHEDULE_PYTHON_PATH = os.getenv("SCHEDULE_PYTHON_PATH", "python").strip()

    # X.com 抓取（可选）
    ENABLE_X_SCRAPER = os.getenv("ENABLE_X_SCRAPER", "false").lower() == "true"
    X_USERS = [u.strip() for u in os.getenv("X_USERS", "").split(",") if u.strip()]
    X_MAX_TWEETS_PER_USER = int(os.getenv("X_MAX_TWEETS_PER_USER", 5))
    X_SCROLL_TIMES = int(os.getenv("X_SCROLL_TIMES", 2))
    X_PAGE_TIMEOUT = int(os.getenv("X_PAGE_TIMEOUT", 45))
    X_BASE_URL = os.getenv("X_BASE_URL", "https://x.com")
    X_USE_PROXY = os.getenv("X_USE_PROXY", "").strip().lower()

    # 来源混合策略（用于送 AI 前的限量样本）
    SOURCE_MIX_ENABLED = os.getenv("SOURCE_MIX_ENABLED", "true").lower() == "true"
    SOURCE_MIX_X_RATIO = float(os.getenv("SOURCE_MIX_X_RATIO", "0.35"))  # 40 条中默认约 14 条 X
    SOURCE_MIX_MIN_X = int(os.getenv("SOURCE_MIX_MIN_X", "6"))

    # 日志配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    @classmethod
    def ensure_output_dir(cls):
        """确保输出目录存在"""
        cls.OUTPUT_DIR.mkdir(exist_ok=True)

    @classmethod
    def is_x_proxy_enabled(cls) -> bool:
        if cls.X_USE_PROXY in ("true", "1", "yes"):
            return True
        if cls.X_USE_PROXY in ("false", "0", "no"):
            return False
        return cls.USE_PROXY

    @classmethod
    def get_report_mode(cls) -> str:
        mode = (cls.REPORT_MODE or "daily").strip().lower()
        if mode in ("daily", "tri_daily", "weekly"):
            return mode
        return "daily"

    @classmethod
    def get_report_window_days(cls) -> int:
        if cls.REPORT_WINDOW_DAYS > 0:
            return cls.REPORT_WINDOW_DAYS
        mode = cls.get_report_mode()
        if mode == "tri_daily":
            return 3
        if mode == "weekly":
            return 7
        return cls.DAYS_TO_KEEP

    @classmethod
    def get_report_title(cls) -> str:
        mode = cls.get_report_mode()
        if mode == "tri_daily":
            return "AI 科技三日报 / AI Tri-Daily Newsletter"
        if mode == "weekly":
            return "AI 科技周报 / AI Weekly Newsletter"
        return "AI 科技日报 / AI Daily Newsletter"
