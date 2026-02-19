# 🤖 AI 科技日报生成器

> 基于 AI 智能筛选的每日科技资讯聚合工具，专注"好玩/好用/新鲜"的 AI 内容

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Powered by Gemini](https://img.shields.io/badge/Powered%20by-Gemini%20API-orange.svg)](https://ai.google.dev/)

---

## ✨ 特性

### 🎯 核心功能
- **AI 智能筛选**：使用 Gemini API 自动筛选高质量内容
- **智能补充系统**：当 AI 返回不足时，自动用规则补充（评分排序）
- **多源聚合**：支持 40+ RSS 源（AI 新闻、技术博客、Twitter 等）
- **全中文输出**：自动翻译英文内容，摘要风格接地气
- **外部配置**：JSON 文件管理 RSS 源，非技术人员也能轻松添加

### 🚀 优化亮点
- ✅ **数量稳定**：从不稳定的 1 条提升到稳定的 20 条（+1900%）
- ✅ **4 种 JSON 解析方法**：大幅提升系统鲁棒性
- ✅ **评分算法**：关键词 + 时效性 + 自动分类
- ✅ **环境变量管理**：API 密钥安全隔离
- ✅ **混合配置模式**：支持外部 JSON + 代码默认配置

---

## 📸 示例输出

生成的日报包含：
- 🧠 **模型侧**：新模型/新能力发布、评测对比、训练/推理/安全、研究突破等
- 🛠️ **工具侧**：开源项目、框架/库/插件、工作流与工程实践、可直接上手的产品与教程

查看完整示例：[output/ai_newsletter_2026-01-28.md](output/ai_newsletter_2026-01-28.md)

---

## 🚀 快速开始

### 1. 环境要求
- Python 3.8+
- Gemini API Key（免费获取：https://ai.google.dev/）

### 2. 安装依赖
```bash
git clone https://github.com/your-username/ai-newsletter.git
cd ai-newsletter/ai_newsletter
pip install -r requirements.txt
```

### 3. 配置 API 密钥
创建 `.env` 文件：
```bash
cp example.env .env
```

编辑 `.env`，填入你的 Gemini API Key：
```env
AI_API_KEY=your-gemini-api-key-here
AI_PROVIDER=google
AI_MODEL=gemini-2.5-flash
```

### 4. 运行
```bash
python main.py
```

生成的日报在 `output/` 目录下，文件名格式：`ai_newsletter_YYYY-MM-DD.md`

---

## ⚙️ 配置说明

### RSS 源管理

**方式一：外部 JSON 文件（推荐）**

编辑 `config/rss_sources.json`：
```json
{
  "ai_news": [
    "https://venturebeat.com/category/ai/feed/",
    "https://your-new-source.com/feed"
  ],
  "twitter": [
    "https://rsshub.app/twitter/user/sama"
  ]
}
```

**方式二：修改代码**

编辑 `config/rss_sources.py`，直接修改 Python 列表。

详细说明：[config/rss_sources_guide.md](config/rss_sources_guide.md)

### 代理设置

如果在国内需要访问 Google API，修改 `.env`：
```env
USE_PROXY=true
PROXY_HOST=127.0.0.1
PROXY_PORT=7890
```

---

## 📊 工作流程

```
[RSS 抓取] → [数据处理] → [AI 筛选] → [智能补充] → [Markdown 生成]
   ↓              ↓              ↓             ↓              ↓
 857 条       40 条 (2天内)   15 条 (AI)    +5 条 (规则)   20 条输出
```

### 智能补充系统

当 AI 返回数量不足时，自动触发：

1. **避免重复**：排除 AI 已选择的 URL
2. **评分排序**：
   - 高价值关键词（GPT-5, Claude, Gemini）+10 分
   - AI 相关关键词（LLM, 大模型）+5 分
   - 工具类关键词（开源, GitHub）+3 分
   - 24 小时内发布 +5 分
3. **自动分类**：根据标题/摘要自动归类
4. **选择前 N 个**：填补数量空缺

---

## 🎨 自定义配置

### 修改筛选标准

编辑 `config/settings.py` 中的 `AI_SYSTEM_PROMPT`：
```python
AI_SYSTEM_PROMPT = """
你是一位 AI 爱好者社区的内容策展人...
筛选标准："三有"原则
- 🎮 有什么好玩的（趣味性 > 严肃性）
- 🛠️ 有什么好用的（实用性 > 理论性）
- 🆕 有什么新鲜的（时效性 > 经典性）
"""
```

### 调整输出数量

```python
AI_TARGET_COUNT = 20  # 默认 20 条
MAX_ITEMS_TO_AI = 40  # 发送给 AI 的数量
```

---

## 🛠️ 项目结构

```
ai_newsletter/
├── main.py                     # 主程序入口
├── config/                     # 配置目录
│   ├── settings.py            # 核心配置（Prompt、API 等）
│   ├── rss_sources.json       # RSS 源配置（外部）
│   ├── rss_sources.py         # RSS 源配置（代码）
│   └── rss_sources_guide.md   # 配置指南
├── core/                       # 核心模块
│   ├── rss_fetcher.py         # RSS 抓取
│   ├── data_processor.py      # 数据处理
│   ├── ai_curator.py          # AI 筛选 + 智能补充
│   └── markdown_generator.py  # Markdown 生成
├── utils/                      # 工具函数
│   └── logger.py              # 日志管理
├── output/                     # 输出目录
│   └── ai_newsletter_*.md     # 生成的日报
├── .env                        # 环境变量（需自己创建）
├── example.env                 # 配置模板
└── OPTIMIZATION_LOG.md         # 优化记录
```

---

## 📖 文档

- [优化记录](OPTIMIZATION_LOG.md) - 详细的优化过程和技术细节
- [RSS 源管理指南](config/rss_sources_guide.md) - 如何添加/管理 RSS 源
- [快速开始指南](QUICKSTART.md) - 更详细的入门教程
- [源头评审与分类流程](源头评审与分类流程.md) - 浏览源头、打备注、输出分类日报

---

## 🐛 常见问题

### Q1: Gemini API 提示限流？
**A:** 免费版限制 15 RPM（每分钟 15 次请求）。等 1 分钟后重试即可。

### Q2: 输出数量总是 1 条？
**A:** 智能补充系统会自动处理。如果仍有问题，检查：
- Gemini API 是否稳定
- `MAX_ITEMS_TO_AI` 是否过大（建议 40）
- 查看日志文件 `run.log`

### Q3: 某个 RSS 源无法抓取？
**A:** 可能原因：
- 源已失效
- 需要代理访问（国外网站）
- 需要登录认证

**解决方法**：从 `config/rss_sources.json` 中移除该源。

### Q4: 如何添加 X/Twitter 博主？
**A:** 推荐使用 **DrissionPage 直抓 x.com**（更不依赖第三方 RSS 服务）。

在 `.env` 配置：
```env
ENABLE_X_SCRAPER=true
X_USERS=sama,karpathy,AnthropicAI
```

如果你仍想用 RSSHub（可能不稳定），格式示例：
```json
"https://rsshub.app/twitter/user/username"
```
详见：[RSS 源管理指南](config/rss_sources_guide.md) 和 `TWITTER_SOLUTION.md`

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 贡献指南
1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交改动 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 优化建议
- 支持更多 AI 模型（Claude、GPT-4 等）
- 添加 Web UI 界面
- 支持邮件推送
- 优化 X 抓取稳定性（应对登录墙/结构变化）

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

## 🙏 致谢

- [Gemini API](https://ai.google.dev/) - AI 内容筛选
- [RSSHub](https://docs.rsshub.app/) - Twitter 等社交媒体 RSS 转换
- [Feedparser](https://pythonhosted.org/feedparser/) - RSS 解析
- [DrissionPage](https://github.com/g1879/DrissionPage) - 浏览器自动化抓取
- [Claude Code](https://claude.ai) - 开发辅助工具

---

## 📞 联系方式

如有问题或建议，欢迎：
- 提交 [Issue](https://github.com/your-username/ai-newsletter/issues)
- 发起 [Discussion](https://github.com/your-username/ai-newsletter/discussions)

---

**版本**：v2.2
**更新日期**：2026-01-28
**维护者**：[@your-username](https://github.com/your-username)

---

⭐ 如果觉得有用，欢迎 Star 支持！
#   a i - d a i l y - n e w s l e t t e r  
 #   a i - d a i l y - n e w s l e t t e r  
 #   a i - d a i l y - n e w s l e t t e r  
 