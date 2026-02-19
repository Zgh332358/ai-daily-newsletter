# 📖 使用指南

## 快速开始

### 1️⃣ 安装依赖

```bash
cd ai_newsletter
pip install -r requirements.txt
```

### 2️⃣ 配置 API 密钥

**方法一：修改配置文件**

编辑 `config/settings.py` 第 23 行：

```python
AI_API_KEY = os.getenv("AI_API_KEY", "填入你的API密钥")
```

**方法二：使用环境变量（推荐）**

```bash
# Windows
set AI_API_KEY=sk-your-api-key-here

# Linux/Mac
export AI_API_KEY=sk-your-api-key-here
```

**方法三：使用 .env 文件**

```bash
cp example.env .env
# 编辑 .env 文件，填入你的配置
```

### 3️⃣ 运行程序

```bash
python main.py
```

程序会自动：
1. 抓取 40+ RSS 源
2. 过滤和清洗数据
3. 调用 AI 筛选精华内容
4. 生成 Markdown 日报到 `output/` 目录

## 配置自定义

### 📡 添加/删除 RSS 源

编辑 `config/rss_sources.py`:

```python
# 添加科技新闻源
TECH_NEWS_SOURCES = [
    "https://your-favorite-site.com/feed/",
    # ...
]

# 添加工具产品源
TOOLS_SOURCES = [
    "https://your-tool-site.com/rss",
    # ...
]
```

### ⚙️ 调整筛选参数

编辑 `config/settings.py`:

```python
class Settings:
    # 保留最近几天的内容
    DAYS_TO_KEEP = 1.5  # 改为 3 保留3天内的

    # AI 筛选数量
    AI_TARGET_COUNT = 20  # 改为 30 获取更多内容

    # 摘要最大长度
    SUMMARY_MAX_LENGTH = 200  # 调整摘要长度
```

### 🤖 修改 AI Prompt

编辑 `config/settings.py` 的 `AI_SYSTEM_PROMPT`:

```python
AI_SYSTEM_PROMPT = """
# 角色
你是一位资深科技编辑...

# 核心指令
1. 筛选标准：[自定义你的筛选标准]
2. 输出数量：[自定义数量]
...
"""
```

## 输出示例

生成的文件：`output/ai_newsletter_2026-01-28.md`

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

### 1. 标题示例
内容摘要...
🔗 [阅读原文](https://...)

...
```

## 常见问题

### Q1: API 调用失败怎么办？

**检查事项：**
- ✅ API 密钥是否正确
- ✅ API URL 是否可访问
- ✅ 网络连接是否正常
- ✅ API 配额是否充足

**降级方案：**
程序会自动降级，返回前 20 条未经 AI 筛选的内容。

### Q2: RSS 抓取失败？

**可能原因：**
- 网络问题
- RSS 源失效
- 反爬虫限制

**解决方案：**
- 程序自动重试 3 次
- 失败的源会跳过，不影响其他源
- 检查 `config/rss_sources.py` 中的 URL 是否有效

### Q3: 如何处理需要登录的 RSS 源？

使用 DrissionPage：

```bash
pip install DrissionPage
```

修改 `core/rss_fetcher.py`，添加浏览器模式抓取。

### Q4: 如何加快抓取速度？

调整批次大小：

```python
# config/settings.py
RSS_BATCH_SIZE = 10  # 增加并发数（注意CPU和网络负载）
```

### Q5: 日报内容质量不理想？

优化 AI Prompt：
- 调整筛选标准
- 修改系统提示词
- 更换 AI 模型（GPT-4 > GPT-3.5）

## 进阶用法

### 🔄 定时运行（计划功能）

**Linux/Mac (Cron):**

```bash
# 每天上午 9 点运行
0 9 * * * cd /path/to/ai_newsletter && python main.py
```

**Windows (Task Scheduler):**

使用任务计划程序创建定时任务。

### 📤 自动推送（计划功能）

未来将支持：
- 飞书消息推送
- 企业微信推送
- 邮件发送

## 技术架构

```
main.py
  ├─ RSSFetcher (并发抓取)
  ├─ DataProcessor (去重过滤)
  ├─ AICurator (AI筛选)
  └─ MarkdownGenerator (生成文件)
```

## 开发调试

启用 DEBUG 日志：

```python
# config/settings.py
LOG_LEVEL = "DEBUG"
```

或：

```bash
export LOG_LEVEL=DEBUG
python main.py
```

## 贡献代码

欢迎提交 Pull Request！

1. Fork 项目
2. 创建特性分支
3. 提交改动
4. 发起 Pull Request
