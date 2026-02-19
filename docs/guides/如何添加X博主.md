# 如何从 zara.faces.site/ai 添加 X 博主

## 📋 步骤说明

### 1. 访问页面获取博主列表

访问：https://zara.faces.site/ai

在 "People to Follow on X" 部分，你会看到推荐的 X/Twitter 博主列表。

### 2. 提取用户名

记录下博主的 X 用户名（@username 格式），例如：
- @karpathy
- @sama
- @ylecun
- @goodside

### 3. 转换为 RSS 链接

**方法 A：使用 RSSHub（推荐）**

格式：`https://rsshub.app/twitter/user/用户名`

示例：
```
@karpathy → https://rsshub.app/twitter/user/karpathy
@sama → https://rsshub.app/twitter/user/sama
```

**方法 B：使用 Nitter（备选）**

格式：`https://nitter.net/用户名/rss`

示例：
```
@karpathy → https://nitter.net/karpathy/rss
@sama → https://nitter.net/sama/rss
```

### 4. 添加到配置文件

编辑 `config/rss_sources.py` 文件，在 `TWITTER_RSS_SOURCES` 列表中添加：

```python
TWITTER_RSS_SOURCES = [
    # 你的新博主
    "https://rsshub.app/twitter/user/karpathy",  # Andrej Karpathy
    "https://rsshub.app/twitter/user/sama",  # Sam Altman

    # ... 现有博主
]
```

### 5. 测试可用性

运行测试脚本检查 RSS 源是否可用：

```bash
python scripts/add_twitter_rss.py check
```

---

## 🔧 自动化工具

我已经创建了一个辅助工具 `add_twitter_rss.py`，包含了常见的 AI 领域专家：

**查看推荐列表**：
```bash
python scripts/add_twitter_rss.py
```

**检查可用性**：
```bash
python scripts/add_twitter_rss.py check
```

---

## 📝 已添加的 AI 专家（参考）

当前配置已包含以下博主：

### OpenAI 相关
- Sam Altman (@sama) - OpenAI CEO
- Greg Brockman (@gdb) - OpenAI President

### AI 研究学者
- Andrej Karpathy (@karpathy) - AI 教育者
- Yann LeCun (@ylecun) - Meta AI 首席科学家
- Riley Goodside (@goodside) - Prompt Engineering 专家

### AI 工程实践
- Simon Willison (@simonw) - AI 工具专家
- Swyx (@swyx) - AI Engineering
- Pieter Levels (@levelsio) - AI 产品

### AI 投资与趋势
- Naval Ravikant (@naval)
- Marc Andreessen (@pmarca) - a16z
- Elon Musk (@elonmusk)

### 其他
- Anthropic 官方 (@AnthropicAI)
- Linus Lee (@thesephist)

---

## ⚠️ 注意事项

### RSSHub vs Nitter

**RSSHub（推荐）**：
- ✅ 更稳定
- ✅ 支持更多特性
- ✅ 活跃维护
- ⚠️ 公共实例可能限流
- 💡 建议自建实例

**Nitter（备选）**：
- ✅ 轻量级
- ✅ 隐私友好
- ⚠️ 公共实例经常失效
- 💡 需要找到可用实例

### 如果 RSS 源失效

1. **检查实例状态**：
   - RSSHub 状态页：https://status.rsshub.app
   - Nitter 实例列表：https://github.com/zedeus/nitter/wiki/Instances

2. **切换实例**：
   ```python
   # 从
   "https://rsshub.app/twitter/user/karpathy"
   # 改为
   "https://另一个实例.com/twitter/user/karpathy"
   ```

3. **自建服务**（推荐，长期稳定）：
   - RSSHub 部署文档：https://docs.rsshub.app/install/
   - 支持 Docker 一键部署

---

## 🚀 快速添加新博主

如果你在 zara.faces.site/ai 页面发现新的博主：

**快速脚本**（Linux/Mac）：
```bash
#!/bin/bash
USERNAME="karpathy"  # 替换为博主用户名
RSSHUB_URL="https://rsshub.app/twitter/user/${USERNAME}"
echo "\"$RSSHUB_URL\",  # ${USERNAME}" >> temp_rss.txt
```

**Windows PowerShell**：
```powershell
$username = "karpathy"  # 替换为博主用户名
$url = "https://rsshub.app/twitter/user/$username"
"    `"$url`",  # $username" | Out-File -Append -FilePath temp_rss.txt
```

然后手动复制 `temp_rss.txt` 的内容到 `config/rss_sources.py`。

---

## 💡 推荐策略

根据你的兴趣选择博主类型：

**大模型研究**：
- @karpathy, @ylecun, @goodside

**AI 产品开发**：
- @simonw, @swyx, @levelsio

**AI 行业趋势**：
- @sama, @pmarca, @naval

**AI 安全与伦理**：
- @AnthropicAI, @ylecun

---

有任何问题欢迎反馈！
