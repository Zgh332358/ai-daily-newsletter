# 🐦 X/Twitter 爬虫使用指南（直抓 x.com）

## 📋 方案说明

当前推荐使用 **DrissionPage 直抓 x.com 网页** 获取公开账号的最新推文：
- 不依赖 RSSHub/Nitter（公共实例目前普遍不稳定/不可用）
- 抓取失败可自动降级，不影响 RSS 日报生成

流程：
```
x.com 网页 → DrissionPage 访问 → DOM/XPath 提取推文 → 合并到 RSS → AI 筛选 → 生成日报
```

---

## 🚀 快速开始

### 1) 安装依赖

推荐直接运行：
```bash
setup_twitter_scraper.bat
```

或手动安装：
```bash
pip install DrissionPage
```

---

### 2) 本地测试是否能抓到推文

```bash
python core/xcom_scraper.py
```

如果成功，你会看到类似输出（数量/内容会变化）：
```
抓取完成：15 条
1. AnthropicAI | 2026-02-11T21:15:03.000Z
...
https://x.com/AnthropicAI/status/...
```

---

### 3) 接入日报生成

编辑 `.env`，新增/修改：
```env
ENABLE_X_SCRAPER=true
X_USERS=sama,karpathy,AnthropicAI,gdb,ylecun
X_MAX_TWEETS_PER_USER=5
X_SCROLL_TIMES=2
```

运行：
```bash
python main.py
```

程序会在 RSS 抓取后追加一个可选阶段：`阶段 1.5: X.com 抓取（可选）`，抓到的推文会一起进入 AI 筛选。

---

## ⚙️ 配置说明（.env）

- `ENABLE_X_SCRAPER`：是否启用 X 抓取（`true/false`）
- `X_USERS`：用户名列表（逗号分隔，不要带 @）
- `X_MAX_TWEETS_PER_USER`：每个用户最多抓多少条
- `X_SCROLL_TIMES`：向下滚动加载更多的次数（次数越多越慢）
- `X_PAGE_TIMEOUT`：打开页面超时（秒）
- `X_USE_PROXY`：是否对 X 抓取启用代理（空=跟随 `USE_PROXY`）

---

## 🐛 常见问题

### 1) 抓不到推文 / 返回 0 条
可能原因：
- 触发登录墙/验证（例如“正在确认你是不是机器人”）
- 网络无法访问 x.com（国内网络通常需要代理）
- 页面结构变化（需要更新选择器）

建议排查：
1. 先运行 `python core/xcom_scraper.py`
2. 如在国内网络：确认本地代理已启动，并检查 `.env` 的 `PROXY_HOST/PROXY_PORT`
3. 如果你希望程序自动检测代理端口，可保持 `PROXY_CHECK=true`（默认）

### 2) 代理开了但程序提示“代理不可用”
说明本机 `PROXY_HOST:PROXY_PORT` 没有监听。
- 先启动代理客户端（Clash 等）
- 或把 `.env` 的 `PROXY_PORT` 改成你实际端口

### 3) 浏览器启动失败（Chrome/Edge）
DrissionPage 需要本机可用的 Chromium 内核浏览器。
- 安装 Chrome 或 Edge
- 如果需要指定浏览器路径，可参考 DrissionPage 文档设置 `ChromiumOptions().set_browser_path(...)`

---

## 📌 备注

- 该方案依赖网页结构与反爬策略，可能随时变动；建议把它当作“增强信息源”，不要当作唯一来源。
