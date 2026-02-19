# Twitter/X 数据抓取解决方案

## 🎯 问题
当前项目无法抓取 Twitter/X 的前沿 AI 信息，这些信息对于 AI 日报非常重要。

---

## 💡 解决方案（按推荐顺序）

### 方案 1：尝试其他 RSSHub 实例（最简单）⭐⭐⭐⭐⭐

#### 可用的 RSSHub 公共实例列表

```
https://rsshub.app                    # 官方实例（可能被限流）
https://rss.rssforever.com            # 备用实例 1
https://rsshub.rssforever.com         # 备用实例 2
https://rsshub.feeded.xyz             # 备用实例 3
https://rsshub.ktachibana.party       # 备用实例 4
https://rsshub.liumingye.cn           # 备用实例 5（国内）
```

#### 操作步骤

1. **手动测试哪个实例可用**

在浏览器中打开以下链接，看哪个能正常显示：
```
https://rsshub.app/twitter/user/sama
https://rss.rssforever.com/twitter/user/sama
https://rsshub.rssforever.com/twitter/user/sama
https://rsshub.feeded.xyz/twitter/user/sama
```

2. **修改配置文件**

找到可用的实例后，编辑 `config/rss_sources.json`：

```json
{
  "twitter": [
    "https://可用实例.com/twitter/user/sama",
    "https://可用实例.com/twitter/user/karpathy",
    "https://可用实例.com/twitter/user/AnthropicAI",
    "https://可用实例.com/twitter/user/gdb",
    "https://可用实例.com/twitter/user/ylecun",
    "https://可用实例.com/twitter/user/goodside",
    "https://可用实例.com/twitter/user/simonw",
    "https://可用实例.com/twitter/user/swyx"
  ]
}
```

3. **运行测试**
```bash
python main.py
```

#### 优点
- ✅ 最简单，只需修改 URL
- ✅ 不需要额外开发
- ✅ 5 分钟内可以完成

#### 缺点
- ⚠️ 公共实例可能随时失效
- ⚠️ 需要定期检查和更换

---

### 方案 2：使用 Nitter RSS（备选方案）⭐⭐⭐⭐

Nitter 是 Twitter 的开源前端，也提供 RSS 功能。

#### Nitter 实例列表
```
https://nitter.net
https://nitter.poast.org
https://nitter.privacydev.net
https://nitter.cz
```

#### RSS 格式
```
https://nitter.net/用户名/rss
```

#### 配置示例
```json
{
  "twitter": [
    "https://nitter.net/sama/rss",
    "https://nitter.net/karpathy/rss",
    "https://nitter.net/AnthropicAI/rss"
  ]
}
```

#### 优点
- ✅ 比 RSSHub 更稳定
- ✅ 专门为 Twitter 设计
- ✅ 有多个公共实例

#### 缺点
- ⚠️ 部分实例可能被限流
- ⚠️ 需要测试找到可用实例

---

### 方案 3：自建 RSSHub 实例（最稳定）⭐⭐⭐⭐⭐

如果你有服务器或 VPS，这是最稳定的方案。

#### 使用 Docker 部署（推荐）

1. **安装 Docker**
```bash
# Linux
curl -fsSL https://get.docker.com | sh

# Windows/Mac
# 下载 Docker Desktop
```

2. **运行 RSSHub**
```bash
docker run -d \
  --name rsshub \
  -p 1200:1200 \
  diygod/rsshub
```

3. **访问你的实例**
```
http://你的服务器IP:1200/twitter/user/sama
```

4. **修改配置**
```json
{
  "twitter": [
    "http://你的服务器IP:1200/twitter/user/sama",
    "http://你的服务器IP:1200/twitter/user/karpathy"
  ]
}
```

#### 优点
- ✅ 完全可控，最稳定
- ✅ 不受公共实例限流影响
- ✅ 可以配置 Twitter API Key（更多数据）

#### 缺点
- ⚠️ 需要服务器（成本约 $5/月）
- ⚠️ 需要一定的技术能力

#### 详细文档
https://docs.rsshub.app/install/

---

### 方案 4：使用 DrissionPage 直接爬取（最灵活）⭐⭐⭐

这就是文档中提到的那个方案，适合长期使用。

#### 安装依赖
```bash
pip install DrissionPage
```

#### 示例代码

创建 `twitter_scraper.py`：

```python
"""使用 DrissionPage 爬取 Twitter"""
from DrissionPage import ChromiumPage
import re
from datetime import datetime

class TwitterScraper:
    def __init__(self):
        self.page = ChromiumPage()
    
    def scrape_user_tweets(self, username, max_tweets=10):
        """爬取指定用户的推文"""
        url = f"https://twitter.com/{username}"
        self.page.get(url)
        
        # 等待页面加载
        self.page.wait.load_start()
        
        tweets = []
        # 查找推文元素
        tweet_elements = self.page.eles('tag:article')[:max_tweets]
        
        for tweet in tweet_elements:
            try:
                # 提取推文内容
                text = tweet.ele('tag:div[data-testid="tweetText"]').text
                
                # 提取时间
                time_elem = tweet.ele('tag:time')
                pub_date = time_elem.attr('datetime') if time_elem else ''
                
                # 提取链接
                link_elem = tweet.ele('tag:a[href*="/status/"]')
                link = f"https://twitter.com{link_elem.attr('href')}" if link_elem else ''
                
                tweets.append({
                    'title': text[:100],  # 前100字作为标题
                    'summary': text,
                    'link': link,
                    'pub_date': pub_date,
                    'author': username
                })
            except:
                continue
        
        return tweets
    
    def close(self):
        self.page.quit()

# 使用示例
if __name__ == "__main__":
    scraper = TwitterScraper()
    
    users = ['sama', 'karpathy', 'AnthropicAI']
    all_tweets = []
    
    for user in users:
        print(f"正在爬取 @{user}...")
        tweets = scraper.scrape_user_tweets(user, max_tweets=5)
        all_tweets.extend(tweets)
        print(f"  获取 {len(tweets)} 条推文")
    
    scraper.close()
    
    print(f"\n总计获取 {len(all_tweets)} 条推文")
```

#### 集成到项目

修改 `core/rss_fetcher.py`，添加 Twitter 爬取功能：

```python
def fetch_twitter_content(self, usernames):
    """使用 DrissionPage 爬取 Twitter"""
    try:
        from twitter_scraper import TwitterScraper
        scraper = TwitterScraper()
        
        all_tweets = []
        for username in usernames:
            tweets = scraper.scrape_user_tweets(username, max_tweets=10)
            all_tweets.extend(tweets)
        
        scraper.close()
        return all_tweets
    except Exception as e:
        logger.error(f"Twitter 爬取失败: {e}")
        return []
```

#### 优点
- ✅ 不依赖第三方服务
- ✅ 可以获取最新内容
- ✅ 完全可控

#### 缺点
- ⚠️ 技术复杂度高
- ⚠️ 需要处理反爬虫（可能需要登录）
- ⚠️ 维护成本高
- ⚠️ 可能违反 Twitter 服务条款

---

### 方案 5：使用 Twitter API（官方但昂贵）⭐⭐

#### 费用
- Free Tier: $0/月（几乎无法使用，每月 1500 条推文）
- Basic: $100/月（10,000 条推文）
- Pro: $5,000/月（1,000,000 条推文）

#### 不推荐原因
- ❌ 免费版额度太少
- ❌ 付费版太贵
- ❌ 需要申请和审核

---

## 🎯 推荐方案

### 立即可用（今天就能用）
1. **方案 1**：尝试其他 RSSHub 实例（5 分钟）
2. **方案 2**：尝试 Nitter RSS（10 分钟）

### 长期稳定（值得投入）
3. **方案 3**：自建 RSSHub（如果有服务器）
4. **方案 4**：DrissionPage 爬取（如果有开发资源）

---

## 📝 快速操作指南

### 立即测试 RSSHub 实例

1. 在浏览器中依次打开以下链接：

```
https://rsshub.app/twitter/user/sama
https://rss.rssforever.com/twitter/user/sama
https://rsshub.rssforever.com/twitter/user/sama
https://rsshub.feeded.xyz/twitter/user/sama
https://rsshub.liumingye.cn/twitter/user/sama
```

2. 找到能正常显示 RSS 内容的实例

3. 修改 `config/rss_sources.json`：

```json
{
  "twitter": [
    "https://可用实例/twitter/user/sama",
    "https://可用实例/twitter/user/karpathy",
    "https://可用实例/twitter/user/AnthropicAI",
    "https://可用实例/twitter/user/gdb",
    "https://可用实例/twitter/user/ylecun",
    "https://可用实例/twitter/user/goodside",
    "https://可用实例/twitter/user/simonw",
    "https://可用实例/twitter/user/swyx",
    "https://可用实例/twitter/user/levelsio",
    "https://可用实例/twitter/user/naval",
    "https://可用实例/twitter/user/pmarca",
    "https://可用实例/twitter/user/elonmusk",
    "https://可用实例/twitter/user/thesephist"
  ]
}
```

4. 运行测试：
```bash
python main.py
```

---

## 🔧 故障排查

### 如果所有 RSSHub 实例都不可用

1. **检查网络**
   - 确认能访问 Twitter.com
   - 如果在国内，可能需要代理

2. **尝试 Nitter**
   - 使用方案 2 的 Nitter RSS

3. **考虑自建**
   - 如果有服务器，自建 RSSHub 是最稳定的

### 如果爬取速度慢

1. **减少用户数量**
   - 只保留最重要的 5-10 个用户

2. **调整抓取频率**
   - 不要每次都抓取所有用户

---

## 📞 需要帮助？

如果遇到问题，可以：
1. 查看 RSSHub 文档：https://docs.rsshub.app/
2. 查看 Nitter 实例列表：https://github.com/zedeus/nitter/wiki/Instances
3. 查看 DrissionPage 文档：https://drissionpage.cn/

---

**更新时间**：2026-02-11
**状态**：待测试
