"""快速测试 Twitter RSS 抓取"""
import feedparser
import requests
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import Settings


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# 测试 Twitter 源
twitter_sources = [
    "https://nitter.net/sama/rss",
    "https://nitter.net/karpathy/rss",
    "https://nitter.net/AnthropicAI/rss",
]

print("=" * 70)
print("Twitter RSS 抓取测试")
print("=" * 70)

# 获取代理配置
proxies = Settings.get_proxies()
print(f"\n代理配置: {proxies}\n")

for url in twitter_sources:
    print(f"\n🔍 测试: {url}")
    print("-" * 70)
    
    try:
        # 使用代理抓取
        response = requests.get(url, proxies=proxies, timeout=10)
        
        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            
            if feed.entries:
                print(f"✅ 成功！获取 {len(feed.entries)} 条推文")
                
                # 显示第一条
                if feed.entries:
                    first = feed.entries[0]
                    print(f"\n第一条推文:")
                    print(f"  标题: {first.get('title', 'N/A')[:80]}")
                    print(f"  链接: {first.get('link', 'N/A')}")
                    print(f"  时间: {first.get('published', 'N/A')}")
            else:
                print(f"⚠️ 响应成功但无内容")
        else:
            print(f"❌ HTTP {response.status_code}")
            
    except requests.exceptions.Timeout:
        print(f"❌ 超时（可能是代理问题）")
    except requests.exceptions.ProxyError:
        print(f"❌ 代理连接失败")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)
