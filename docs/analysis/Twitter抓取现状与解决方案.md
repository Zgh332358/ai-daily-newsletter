# 🐦 X 内容抓取 - 现状与解决方案

## 📊 当前状态（2026-02-12）

### 1) RSSHub 公共实例：基本不可用
- 现象：多数实例对 `twitter/user/:id` 返回 `503` 页面
- 典型报错：`ConfigNotFoundError: Twitter API is not configured`
- 结论：**公共 RSSHub 不再“开箱即用”抓 X**（多数需要站点侧配置 Twitter API）

### 2) Nitter RSS：大面积失效
- 现象：超时、连接被重置、返回“确认你是不是机器人”等页面
- 结论：**靠公共 Nitter 实例不稳定**

### 3) DrissionPage 直抓 x.com：可行（已在本项目本机实测）
- 方式：打开 `https://x.com/<username>`，用 DOM/XPath 提取 `tweetText`、`status` 链接、`datetime`
- 实测：可抓到如 `@AnthropicAI` 在 `2026-02-11` 的更新内容

---

## ✅ 当前推荐方案：DrissionPage 直抓 x.com（免费）

### 优点
- ✅ 不依赖 RSSHub/Nitter
- ✅ 免费、可控
- ✅ 已经接入到 `main.py`（失败可降级，不影响 RSS 日报）

### 缺点/风险
- ⚠️ 网页结构/反爬策略随时变化，可能需要维护选择器
- ⚠️ 国内网络通常需要代理访问 x.com
- ⚠️ 浏览器自动化比 RSS 慢（但每天跑一次通常可接受）

### 使用方法（3 步）

1) 安装依赖（推荐脚本）
```bash
setup_twitter_scraper.bat
```

2) 本地测试是否能抓到推文
```bash
python core/xcom_scraper.py
```

3) 启用并运行日报
在 `.env` 增加：
```env
ENABLE_X_SCRAPER=true
X_USERS=sama,karpathy,AnthropicAI,gdb,ylecun
X_MAX_TWEETS_PER_USER=5
X_SCROLL_TIMES=2
```
然后运行：
```bash
python main.py
```

---

## 🧩 备选方案

### 方案 A：自建 RSSHub（需要额外配置）
依赖你自己的 RSSHub 实例 + 可能需要配置 Twitter API（否则会出现“not configured”）。
适合：有服务器、追求长期稳定、愿意维护服务端配置。

### 方案 B：第三方 Twitter API（付费）
适合：需要 SLA、对稳定性要求高。

### 方案 C：暂时不抓 X（只用 RSS）
适合：RSS 源已经足够、或网络/代理条件不满足。

---

## 🔧 代理提醒（重要）

如果 `.env` 配了 `USE_PROXY=true`，但本机 `PROXY_HOST:PROXY_PORT` 没有启动，程序会提示代理不可用并尝试直连。
请确保：
- 代理客户端已启动
- 端口配置正确（常见端口：7890/7897 等，以你本机实际为准）
| 自建 RSSHub | $5/月 | ⭐⭐⭐⭐⭐ | 1小时 | 极低 | ⭐⭐⭐⭐⭐ |
| DrissionPage | 免费 | ⭐⭐⭐ | 2小时 | 中等 | ⭐⭐⭐ |
| 禁用 Twitter | 免费 | N/A | 5分钟 | 无 | ⭐⭐ |
| 第三方 API | $29+/月 | ⭐⭐⭐⭐ | 1小时 | 低 | ⭐⭐ |

---

**你想选择哪个方案？我可以立即帮你实施。**
