# 🚀 快速开始指南

## 30秒启动

```bash
# 1. 进入项目目录
cd ai_newsletter

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API 密钥（二选一）
# 方式A: 环境变量
export AI_API_KEY="你的API密钥"

# 方式B: 修改配置文件
# 编辑 config/settings.py，第23行设置 AI_API_KEY

# 4. 运行
python main.py

# 5. 查看结果
# 生成的日报在 output/ 目录
```

## ✅ 检查清单

运行前请确保：

- [x] Python 3.8+ 已安装
- [x] 依赖包已安装 (`pip install -r requirements.txt`)
- [x] API 密钥已配置
- [x] 网络连接正常

## 📦 安装依赖详解

```bash
pip install feedparser==6.0.10       # RSS 解析
pip install requests==2.31.0          # HTTP 请求
pip install python-dateutil==2.8.2    # 日期处理
pip install aiohttp==3.9.1            # 异步支持
```

或一键安装：
```bash
pip install -r requirements.txt
```

## 🔑 API 密钥配置

### 方法 1: 环境变量（推荐）

**Windows:**
```cmd
set AI_API_KEY=sk-your-api-key-here
set AI_API_URL=https://api.openai.com/v1/chat/completions
set AI_MODEL=gpt-4
```

**Linux/Mac:**
```bash
export AI_API_KEY="sk-your-api-key-here"
export AI_API_URL="https://api.openai.com/v1/chat/completions"
export AI_MODEL="gpt-4"
```

### 方法 2: 修改配置文件

编辑 `config/settings.py`:

```python
class Settings:
    AI_API_URL = "https://api.openai.com/v1/chat/completions"
    AI_API_KEY = "sk-your-api-key-here"  # 修改这里
    AI_MODEL = "gpt-4"  # 或其他模型
```

### 方法 3: 使用 .env 文件

```bash
cp example.env .env
# 编辑 .env 文件
```

## 🎯 第一次运行

```bash
python main.py
```

**预期输出：**

```
============================================================
🚀 AI 科技日报生成器启动
============================================================
📡 RSS 源总数: 48 个

--- 阶段 1: RSS 抓取 ---
正在抓取: https://techcrunch.com/feed/
✓ 成功抓取: 15 条
...
总计抓取: 1253 条内容

--- 阶段 2: 数据处理 ---
去重: 1253 -> 1108 条
时间过滤: 1108 -> 487 条 (保留 1.5 天内)
✓ 数据处理完成: 487 条有效数据

--- 阶段 3: AI 内容筛选 ---
准备 AI 筛选: 487 条内容 -> 目标 20 条
调用 AI API: https://...
✓ AI 筛选完成: 20 条精选内容

--- 阶段 4: 生成 Markdown ---
✓ Markdown 文件已生成: /path/to/output/ai_newsletter_2026-01-28.md

============================================================
✅ 日报生成完成！
📄 文件位置: output/ai_newsletter_2026-01-28.md
📊 精选内容: 20 条
============================================================
```

## 📂 查看结果

生成的日报文件位于：
```
output/ai_newsletter_2026-01-28.md
```

文件格式示例：

```markdown
# 🤖 AI 科技日报
## 📅 2026年01月28日

### 📊 本次统计
- **RSS 源数量**: 48 个
- **原始抓取**: 1253 条
- **过滤后**: 487 条
- **AI 精选**: 20 条

---

## 📰 科技新闻

### 1. OpenAI 发布 GPT-5 预览版
OpenAI 今日宣布推出 GPT-5 的早期预览...
🔗 [阅读原文](https://...)

...
```

## 🔧 常见问题

### ❌ 问题: ModuleNotFoundError

**解决：** 确认依赖已安装
```bash
pip install -r requirements.txt
```

### ❌ 问题: API 调用失败

**检查：**
1. API 密钥是否正确
2. 网络是否可访问 API URL
3. API 配额是否充足

**降级方案：** 程序会自动返回前20条未经筛选的内容

### ❌ 问题: 抓取速度慢

**调整并发数：**
```python
# config/settings.py
RSS_BATCH_SIZE = 10  # 增加到 10
```

### ❌ 问题: 内容质量不佳

**优化 Prompt：**
编辑 `config/settings.py` 中的 `AI_SYSTEM_PROMPT`

## 🎨 自定义配置

### 修改 RSS 源

编辑 `config/rss_sources.py`:

```python
TECH_NEWS_SOURCES = [
    "https://your-favorite-site.com/feed/",
    # 添加你喜欢的RSS源
]
```

### 调整筛选参数

编辑 `config/settings.py`:

```python
DAYS_TO_KEEP = 3        # 保留3天内的内容
AI_TARGET_COUNT = 30    # 筛选出30条
SUMMARY_MAX_LENGTH = 300  # 摘要最长300字
```

## 📚 更多文档

- **详细使用指南**: `docs/guides/USAGE.md`
- **项目结构说明**: `docs/analysis/PROJECT_STRUCTURE.md`
- **完整说明文档**: `README.md`

## 🆘 获取帮助

如遇问题：
1. 查看 `docs/guides/USAGE.md` 常见问题章节
2. 启用 DEBUG 日志查看详细信息
3. 检查 API 密钥和网络连接

祝使用愉快！ 🎉
