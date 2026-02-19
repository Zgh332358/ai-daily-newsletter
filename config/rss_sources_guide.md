# RSS 源管理指南

## 📚 概述

本项目支持**两种方式**管理 RSS 订阅源，你可以选择最适合你的方式。

---

## 🎯 方式1：外部 JSON 文件（推荐）

### **优点**
- ✅ 不需要修改代码
- ✅ 适合非技术人员
- ✅ 方便快速添加/删除源

### **如何使用**

#### 1. 编辑 `rss_sources.json` 文件
文件位置：`config/rss_sources.json`

文件结构：
```json
{
  "ai_news": [
    "https://example.com/feed1",
    "https://example.com/feed2"
  ],
  "twitter": [
    "https://rsshub.app/twitter/user/username"
  ]
}
```

#### 2. 添加新的 RSS 源
在对应分类下添加 URL，记得：
- 每行一个 URL（用引号包裹）
- 多个 URL 之间用**逗号**分隔
- 最后一个 URL **不要加逗号**

**示例：添加新的 AI 新闻源**
```json
{
  "ai_news": [
    "https://venturebeat.com/category/ai/feed/",
    "https://the-decoder.com/feed/",
    "https://你的新RSS源.com/feed"  ← 注意这里没有逗号（最后一个）
  ]
}
```

#### 3. 添加新的 X/Twitter 博主

目前抓取 X/Twitter 有两种方式：

**方式 A（推荐）：直抓 x.com（DrissionPage）**

在 `.env` 中配置：
```env
ENABLE_X_SCRAPER=true
X_USERS=sama,karpathy,AnthropicAI
```

**方式 B（RSSHub/Nitter RSS）：可能不稳定**

如果你仍想在 `rss_sources.json` 中配置 Twitter RSS（例如 RSSHub），格式示例：

```json
{
  "twitter": [
    "https://rsshub.app/twitter/user/sama",
    "https://rsshub.app/twitter/user/你想添加的用户名"
  ]
}
```

> 提醒：近期不少公共 RSSHub 实例会返回 `503` 并提示 `Twitter API is not configured`，属于实例侧配置问题。

#### 4. 保存并运行
保存文件后，直接运行 `python main.py`，程序会自动读取 JSON 文件。

---

## 🛠️ 方式2：修改代码（传统方式）

### **适合场景**
- 想完全控制配置
- 需要添加复杂逻辑
- 不想依赖外部文件

### **如何使用**

#### 1. 删除或重命名 `rss_sources.json`
如果不想使用外部文件，删除或重命名这个文件即可。

#### 2. 编辑 `rss_sources.py` 文件
找到对应的 Python 列表，直接添加 URL：

```python
AI_NEWS_SOURCES = [
    "https://venturebeat.com/category/ai/feed/",
    "https://你的新RSS源.com/feed",  # 添加新源
]
```

---

## 📂 RSS 源分类说明

| 分类 | 说明 | 示例 |
|------|------|------|
| `ai_news` | AI 新闻与资讯媒体 | VentureBeat, 量子位 |
| `llm_companies` | 大模型公司官方博客 | OpenAI, Anthropic |
| `opensource` | AI 开源项目与技术博客 | HuggingFace, Reddit AI |
| `tools` | AI 工具与产品推荐 | Product Hunt, 小虎AI |
| `twitter` | X/Twitter AI 领域专家 | Sam Altman, Karpathy |

---

## �� 如何找到 RSS 源？

### **方法1：查看网站底部**
很多网站在页面底部有 RSS 图标（📡）或链接。

### **方法2：添加 `/feed` 或 `/rss`**
尝试在网站 URL 后加：
- `https://网站.com/feed`
- `https://网站.com/rss`
- `https://网站.com/atom.xml`

### **方法3：使用 RSS 发现工具**
- Chrome 插件：RSS Feed Reader
- 在线工具：https://www.rssboard.org/rss-autodiscovery

### **方法4：Twitter/X 用户（通过 RSSHub）**
格式：`https://rsshub.app/twitter/user/用户名`

**示例：**
- Sam Altman：`https://rsshub.app/twitter/user/sama`
- 找到用户主页 → 看 URL 最后的用户名 → 替换到上面格式

---

## ✅ 验证配置是否正确

### **运行检查脚本**
```bash
python scripts/add_twitter_rss.py check
```

### **运行主程序（测试模式）**
编辑 `main.py` 第 24 行：
```python
test_mode = True  # 只抓取少量源测试
```

然后运行：
```bash
python main.py
```

---

## 🐛 常见问题

### **Q1: 修改了 JSON 文件，但程序还是用旧配置？**
**A:** 检查：
1. JSON 文件路径是否正确（应该在 `config/` 目录下）
2. JSON 格式是否正确（用在线 JSON 校验工具检查）
3. 是否有语法错误（多余的逗号、缺少引号）

### **Q2: 某个 RSS 源无法抓取？**
**A:** 可能原因：
- 源已失效（网站关闭或改版）
- 需要代理访问（国外网站）
- 需要登录认证

**解决方法：**
- 在浏览器中打开 URL，看能否访问
- 使用 RSSHub 等第三方服务转换

### **Q3: 如何禁用某个分类的所有源？**
**A:** 在 JSON 中将对应数组设为空：
```json
{
  "twitter": []  ← 禁用所有 Twitter 源
}
```

### **Q4: JSON 文件中可以添加注释吗？**
**A:** JSON 标准不支持注释。如果需要备注，可以：
1. 在这个文档里记录
2. 或者暂时注释掉的源，直接删除即可

---

## 🎨 推荐的 RSS 源

### **AI 新闻（中文）**
- 量子位：`https://www.qbitai.com/feed`
- 机器之心：`https://www.jiqizhixin.com/rss`

### **AI 新闻（英文）**
- VentureBeat AI：`https://venturebeat.com/category/ai/feed/`
- The Decoder：`https://the-decoder.com/feed/`

### **技术博客**
- Simon Willison：`https://simonwillison.net/atom/everything/`
- 宝玉：`https://baoyu.io/feed.xml`

### **Reddit 社区**
- r/LocalLLaMA：`https://www.reddit.com/r/LocalLLaMA/.rss`
- r/MachineLearning：`https://www.reddit.com/r/MachineLearning/.rss`

### **Twitter AI 专家**
- Sam Altman (OpenAI CEO)：`https://rsshub.app/twitter/user/sama`
- Andrej Karpathy：`https://rsshub.app/twitter/user/karpathy`
- Yann LeCun：`https://rsshub.app/twitter/user/ylecun`

---

## 📞 需要帮助？

如果遇到问题：
1. 检查 JSON 语法是否正确
2. 查看程序运行日志（`run.log`）
3. 参考 `example.env` 确认配置

---

**更新日期**：2026-01-28
**版本**：v2.0
