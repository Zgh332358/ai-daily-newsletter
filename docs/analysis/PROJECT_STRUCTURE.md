# 📂 项目结构说明

## 目录树

```
ai_newsletter/
├── config/                      # 配置模块
│   ├── __init__.py             # 模块初始化
│   ├── rss_sources.py          # RSS 订阅源列表（40+ 源）
│   └── settings.py             # 全局配置（API密钥、参数等）
│
├── core/                        # 核心功能模块
│   ├── __init__.py             # 模块初始化
│   ├── rss_fetcher.py          # RSS 抓取器（支持并发、重试）
│   ├── data_processor.py       # 数据处理器（去重、过滤、清洗）
│   ├── ai_curator.py           # AI 筛选器（调用 AI API）
│   └── markdown_generator.py   # Markdown 生成器（日报输出）
│
├── utils/                       # 工具模块
│   ├── __init__.py             # 模块初始化
│   ├── logger.py               # 日志工具
│   └── helpers.py              # 辅助函数（URL验证、文本截断等）
│
├── output/                      # 输出目录（存放生成的日报）
│
├── main.py                      # 主程序入口
├── requirements.txt             # Python 依赖列表
├── README.md                    # 项目说明文档
├── USAGE.md                     # 详细使用指南
├── example.env                  # 环境变量示例
└── .gitignore                   # Git 忽略配置
```

## 文件功能详解

### 📋 配置文件

| 文件 | 说明 | 主要内容 |
|------|------|---------|
| `config/rss_sources.py` | RSS 源配置 | 科技新闻源 (25个) + 工具产品源 (23个) |
| `config/settings.py` | 全局配置类 | API配置、过滤参数、Prompt模板 |
| `example.env` | 环境变量示例 | API密钥配置模板 |

### ⚙️ 核心模块

| 模块 | 类名 | 主要方法 | 功能 |
|------|------|---------|------|
| `rss_fetcher.py` | `RSSFetcher` | `fetch_feeds()` | 批量并发抓取 RSS |
| `data_processor.py` | `DataProcessor` | `process_items()` | 去重、过滤、清洗 |
| `ai_curator.py` | `AICurator` | `curate()` | AI 内容筛选 |
| `markdown_generator.py` | `MarkdownGenerator` | `generate()` | 生成 Markdown 日报 |

### 🛠️ 工具模块

| 文件 | 功能 |
|------|------|
| `utils/logger.py` | 日志记录配置 |
| `utils/helpers.py` | URL验证、文本处理、分类分组 |

### 📄 文档文件

| 文件 | 用途 |
|------|------|
| `README.md` | 项目介绍、快速开始 |
| `docs/guides/USAGE.md` | 详细使用指南、常见问题 |
| `docs/analysis/PROJECT_STRUCTURE.md` | 本文件，项目结构说明 |

## 数据流图

```mermaid
graph TD
    A[RSS 源列表] --> B[RSSFetcher]
    B --> C[原始数据]
    C --> D[DataProcessor]
    D --> E[去重]
    E --> F[时间过滤]
    F --> G[数据清洗]
    G --> H[限量500条]
    H --> I[AICurator]
    I --> J[AI API]
    J --> K[精选20条]
    K --> L[MarkdownGenerator]
    L --> M[日报文件.md]
```

## 核心类关系

```
Settings (配置中心)
    ↓
main.py
    ├─→ RSSFetcher
    │      └─ feedparser (并发抓取)
    │
    ├─→ DataProcessor
    │      ├─ deduplicate() (去重)
    │      ├─ filter_by_date() (时间过滤)
    │      └─ to_csv_text() (格式转换)
    │
    ├─→ AICurator
    │      ├─ prepare_data() (数据准备)
    │      ├─ call_ai_api() (调用AI)
    │      └─ parse_response() (解析结果)
    │
    └─→ MarkdownGenerator
           └─ generate() (生成文件)
```

## 执行流程

### 阶段 1: RSS 抓取
```python
fetcher = RSSFetcher()
raw_items = await fetcher.fetch_feeds_async(all_urls)
# 输出: 1000+ 条原始数据
```

### 阶段 2: 数据处理
```python
processor = DataProcessor()
processed_items = processor.process_items(raw_items)
# 输出: 500 条有效数据（去重、过滤后）
```

### 阶段 3: AI 筛选
```python
curator = AICurator()
curated_items = curator.curate(processed_items)
# 输出: 20 条精选内容
```

### 阶段 4: 生成日报
```python
generator = MarkdownGenerator()
output_file = generator.generate(curated_items, stats)
# 输出: output/ai_newsletter_2026-01-28.md
```

## 关键技术特性

### 🔄 并发处理
- 使用 `asyncio` + `ThreadPoolExecutor`
- 批次大小: 5 个并发（可配置）
- 自动重试机制（最多 3 次）

### 🧹 数据清洗
- HTML 标签去除
- 多余空白处理
- 文本截断（200字）
- 日期格式标准化

### 🤖 AI 集成
- 支持多种 AI 模型（Gemini、GPT 等）
- CSV 格式输入
- JSON 响应解析
- 降级方案（API 失败时）

### 📝 输出格式
- 分类展示（新闻 / 工具）
- 统计信息
- 格式化链接
- 时间戳

## 配置要点

### 必须配置
- ✅ `AI_API_KEY`: AI API 密钥

### 可选配置
- `DAYS_TO_KEEP`: 时间过滤范围（默认 1.5 天）
- `AI_TARGET_COUNT`: 筛选数量（默认 20 条）
- `RSS_BATCH_SIZE`: 并发批次（默认 5）
- `AI_SYSTEM_PROMPT`: AI 提示词

## 扩展方向

### 🔮 后续功能
- [ ] 定时任务（APScheduler）
- [ ] 飞书推送
- [ ] 企业微信推送
- [ ] 邮件发送
- [ ] Web 界面
- [ ] 数据库存储
- [ ] DrissionPage 集成

### 🎨 自定义方向
- 修改 RSS 源列表
- 调整 AI Prompt
- 更换 AI 模型
- 自定义输出格式（HTML、PDF）
- 添加图片抓取

## 依赖说明

| 包名 | 版本 | 用途 |
|------|------|------|
| `feedparser` | 6.0.10 | RSS 解析 |
| `requests` | 2.31.0 | HTTP 请求 |
| `python-dateutil` | 2.8.2 | 日期解析 |
| `aiohttp` | 3.9.1 | 异步 HTTP |

## 开发建议

### 调试模式
```python
# config/settings.py
LOG_LEVEL = "DEBUG"
```

### 测试单个模块
```python
# 测试 RSS 抓取
from core import RSSFetcher
fetcher = RSSFetcher()
items = fetcher.fetch_feeds(["https://techcrunch.com/feed/"])
print(f"抓取到 {len(items)} 条")

# 测试数据处理
from core import DataProcessor
processor = DataProcessor()
cleaned = processor.process_items(items)

# 测试 AI 筛选
from core import AICurator
curator = AICurator()
result = curator.curate(cleaned)
```

## 性能优化

### 当前性能
- RSS 抓取: ~30-60秒（40个源）
- 数据处理: <1秒
- AI 筛选: ~10-30秒（取决于 API）
- 总耗时: ~1-2分钟

### 优化建议
1. 增加并发数（注意 API 限流）
2. 使用缓存（避免重复抓取）
3. 异步 AI 调用
4. 预过滤低质量源

## 许可证

MIT License - 自由使用和修改
