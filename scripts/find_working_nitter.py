"""寻找可用的 Nitter 实例"""
import requests
import feedparser
import time
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# 更多 Nitter 实例
NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
    "https://nitter.cz",
    "https://nitter.it",
    "https://nitter.unixfox.eu",
    "https://nitter.1d4.us",
    "https://nitter.kavin.rocks",
    "https://nitter.fdn.fr",
    "https://nitter.namazso.eu",
]

TEST_USER = "sama"

print("=" * 70)
print("寻找可用的 Nitter 实例")
print("=" * 70)
print(f"测试用户: @{TEST_USER}\n")

working_instances = []

for instance in NITTER_INSTANCES:
    url = f"{instance}/{TEST_USER}/rss"
    print(f"🔍 {instance}")
    
    try:
        response = requests.get(url, timeout=8)
        
        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            
            if feed.entries and len(feed.entries) > 0:
                print(f"   ✅ 可用！({len(feed.entries)} 条推文)")
                working_instances.append({
                    'instance': instance,
                    'count': len(feed.entries),
                    'first_title': feed.entries[0].get('title', '')[:60]
                })
            else:
                print(f"   ⚠️ 无内容")
        else:
            print(f"   ❌ HTTP {response.status_code}")
            
    except requests.exceptions.Timeout:
        print(f"   ❌ 超时")
    except requests.exceptions.ConnectionError:
        print(f"   ❌ 连接失败")
    except Exception as e:
        print(f"   ❌ {str(e)[:40]}")
    
    time.sleep(0.5)  # 避免请求过快

print("\n" + "=" * 70)
print("测试结果")
print("=" * 70)

if working_instances:
    print(f"\n✅ 找到 {len(working_instances)} 个可用实例：\n")
    
    for item in working_instances:
        print(f"  {item['instance']}")
        print(f"    推文数: {item['count']}")
        print(f"    示例: {item['first_title']}")
        print()
    
    print("💡 推荐配置（复制到 config/rss_sources.json）：\n")
    best = working_instances[0]['instance']
    print('{')
    print('  "twitter": [')
    for user in ["sama", "karpathy", "AnthropicAI", "gdb", "ylecun"]:
        print(f'    "{best}/{user}/rss",')
    print('  ]')
    print('}')
else:
    print("\n❌ 没有找到可用的 Nitter 实例")
    print("\n💡 建议：")
    print("  1. 稍后重试（Nitter 实例可能临时不可用）")
    print("  2. 使用 DrissionPage 爬虫方案")
    print("  3. 自建 RSSHub（最稳定）")

print("\n" + "=" * 70)
