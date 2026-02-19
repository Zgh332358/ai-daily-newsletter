"""测试 Nitter 实例可用性"""
import requests
import feedparser
from datetime import datetime

# Nitter 公共实例列表
NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
    "https://nitter.cz",
    "https://nitter.it",
    "https://nitter.unixfox.eu",
]

# 测试用户
TEST_USERS = ["sama", "karpathy"]

def test_nitter_instance(instance, username):
    """测试单个 Nitter 实例"""
    url = f"{instance}/{username}/rss"
    try:
        # 测试 HTTP 连接
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return False, f"HTTP {response.status_code}", 0
        
        # 测试 RSS 解析
        feed = feedparser.parse(url)
        
        if feed.entries:
            return True, "可用", len(feed.entries)
        else:
            return False, "无内容", 0
            
    except requests.exceptions.Timeout:
        return False, "超时", 0
    except requests.exceptions.ConnectionError:
        return False, "连接失败", 0
    except Exception as e:
        return False, str(e)[:30], 0

def main():
    print("=" * 70)
    print("Nitter 实例可用性测试")
    print("=" * 70)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    working_instances = []
    
    for instance in NITTER_INSTANCES:
        print(f"\n🔍 测试实例: {instance}")
        print("-" * 70)
        
        success_count = 0
        total_tweets = 0
        
        for user in TEST_USERS:
            is_ok, message, count = test_nitter_instance(instance, user)
            
            if is_ok:
                print(f"  ✅ @{user}: {count} 条推文")
                success_count += 1
                total_tweets += count
            else:
                print(f"  ❌ @{user}: {message}")
        
        if success_count > 0:
            working_instances.append({
                'instance': instance,
                'success_rate': f"{success_count}/{len(TEST_USERS)}",
                'total_tweets': total_tweets
            })
            print(f"  ✨ 该实例可用！({success_count}/{len(TEST_USERS)} 个用户)")
        else:
            print(f"  ⚠️ 该实例不可用")
    
    print("\n" + "=" * 70)
    print("测试结果汇总")
    print("=" * 70)
    
    if working_instances:
        print("\n✅ 找到可用的 Nitter 实例：\n")
        for item in working_instances:
            print(f"  {item['instance']}")
            print(f"    - 成功率: {item['success_rate']}")
            print(f"    - 推文数: {item['total_tweets']} 条")
            print()
        
        print("💡 推荐配置：")
        best = working_instances[0]
        print(f"\n编辑 config/rss_sources.json，将 Twitter 源改为：\n")
        print('{')
        print('  "twitter": [')
        for user in ["sama", "karpathy", "AnthropicAI", "gdb", "ylecun"]:
            print(f'    "{best["instance"]}/{user}/rss",')
        print('  ]')
        print('}')
        
        print(f"\n⚠️ 注意：Nitter 的 RSS 格式是 /用户名/rss")
        print(f"   不是 /twitter/user/用户名")
        
    else:
        print("\n❌ 所有 Nitter 实例都不可用")
        print("\n💡 建议方案：")
        print("  1. 稍后重试（Nitter 实例可能临时不可用）")
        print("  2. 自建 RSSHub（最稳定）")
        print("  3. 使用 DrissionPage 直接爬取")
        print("\n详细方案请查看：X抓取技术方案.md")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
