# 🤖 AI 科技日报生成器

基于 N8N 工作流的 Python 实现，自动抓取 RSS 源，使用 AI 筛选精华内容，生成 Markdown 日报。

## ✨ 功能特性

- 📡 **多源抓取**: 支持 40+ 科技新闻和工具 RSS 源
- 🔄 **智能处理**: 自动去重、时间过滤、数据清洗
- 🤖 **AI 筛选**: 使用 Gemini/GPT 从海量信息中提取精华
- 📝 **Markdown 输出**: 生成格式优美的日报文件

## 📂 项目结构

```
ai_newsletter/
├── config/              # 配置模块
│   ├── rss_sources.py  # RSS 源列表
│   └── settings.py     # 全局配置
├── core/                # 核心功能
│   ├── rss_fetcher.py       # RSS 抓取
│   ├── data_processor.py    # 数据处理
│   ├── ai_curator.py        # AI 筛选
│   └── markdown_generator.py # Markdown 生成
├── utils/               # 工具模块
│   ├── logger.py       # 日志工具
│   └── helpers.py      # 辅助函数
├── output/              # 输出目录
├── main.py              # 主程序入口
└── requirements.txt     # 依赖列表
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd ai_newsletter
pip install -r requirements.txt
```

### 2. 配置 API 密钥

编辑 `config/settings.py`，设置你的 AI API 密钥：

```python
AI_API_KEY = "your-api-key-here"
```

或者使用环境变量：

```bash
export AI_API_KEY="your-api-key-here"
export AI_API_URL="https://api.openai.com/v1/chat/completions"
export AI_MODEL="gpt-4"
```

### 3. 运行程序

```bash
python main.py
```

生成的日报文件保存在 `output/` 目录下。

## ⚙️ 配置说明

### RSS 源管理 (config/rss_sources.py)

```python
TECH_NEWS_SOURCES = [
    "https://techcrunch.com/feed/",
    # ... 添加你的 RSS 源
]
```

### 全局配置 (config/settings.py)

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `DAYS_TO_KEEP` | 保留最近几天的内容 | 1.5 |
| `MAX_ITEMS_TO_AI` | 发送给 AI 的最大条目数 | 500 |
| `AI_TARGET_COUNT` | AI 筛选出的目标数量 | 20 |
| `RSS_BATCH_SIZE` | 并发抓取批次大小 | 5 |

## 📊 工作流程

```mermaid
graph LR
    A[RSS源] --> B[批量抓取]
    B --> C[去重过滤]
    C --> D[数据清洗]
    D --> E[AI筛选]
    E --> F[生成Markdown]
```

1. **RSS 抓取**: 并发抓取多个 RSS 源（每批 5 个）
2. **数据处理**:
   - 按 URL 去重
   - 过滤最近 1.5 天的内容
   - 清理 HTML 标签
   - 限制数量（500 条）
3. **AI 筛选**: 调用 AI API，筛选出 20 条精华
4. **生成日报**: 输出 Markdown 文件

## 🔧 高级功能

### 使用 DrissionPage

如果某些 RSS 源需要登录或有反爬虫机制，可以启用 DrissionPage：

```bash
pip install DrissionPage
```

在 `core/rss_fetcher.py` 中集成：

```python
from DrissionPage import ChromiumPage

def fetch_with_browser(url):
    page = ChromiumPage()
    page.get(url)
    # ... 处理动态内容
```

## 📝 示例输出

生成的 Markdown 文件示例：

```markdown
# 🤖 AI 科技日报
## 📅 2026年01月28日

### 📊 本次统计
- **RSS 源数量**: 40 个
- **原始抓取**: 1253 条
- **过滤后**: 487 条
- **AI 精选**: 20 条

---

## 📰 科技新闻

### 1. OpenAI 发布 GPT-5 预览版

OpenAI 今日宣布推出 GPT-5 的早期预览...

🔗 [阅读原文](https://techcrunch.com/...)

...
```

## 🎯 TODO

- [ ] 添加定时任务（APScheduler）
- [ ] 飞书/企业微信推送
- [ ] 支持更多 AI 模型
- [ ] Web 界面
- [ ] 数据持久化（SQLite）

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
