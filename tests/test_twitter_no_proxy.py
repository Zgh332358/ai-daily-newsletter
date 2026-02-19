"""测试不使用代理的 Twitter RSS 抓取"""
import feedparser
import requests
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# 测试 Twitter 源
twitter_sources = [
    "https://nitter.net/sama/rss",
]

print("=" * 70)
print("Twitter RSS 抓取测试（不使用代理）")
print("=" * 70)

for url in twitter_sources:
    print(f"\n🔍 测试: {url}")
    print("-" * 70)
    
    try:
        # 不使用代理
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            
            if feed.entries:
                print(f"✅ 成功！获取 {len(feed.entries)} 条推文")
                
                # 显示前3条
                for i, entry in enumerate(feed.entries[:3], 1):
                    print(f"\n推文 {i}:")
                    print(f"  标题: {entry.get('title', 'N/A')[:80]}")
                    print(f"  链接: {entry.get('link', 'N/A')}")
            else:
                print(f"⚠️ 响应成功但无内容")
        else:
            print(f"❌ HTTP {response.status_code}")
            
    except requests.exceptions.Timeout:
        print(f"❌ 超时")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")

print("\n" + "=" * 70)
