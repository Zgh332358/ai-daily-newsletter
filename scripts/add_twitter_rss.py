"""
X/Twitter RSS 配置助手

由于 Twitter 没有官方 RSS，需要使用第三方服务。
推荐服务：
1. RSSHub (自建或公共实例): https://docs.rsshub.app/routes/social-media#twitter
2. Nitter (自建实例): https://github.com/zedeus/nitter
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ========== 推荐的 AI 领域 X 博主 ==========
# 根据 https://zara.faces.site/ai "People to Follow on X"

RECOMMENDED_AI_EXPERTS = {
    # OpenAI 团队
    "sama": "Sam Altman - OpenAI CEO",
    "gdb": "Greg Brockman - OpenAI President",
    "thesephist": "Linus Lee - Thesephist",

    # AI 研究者
    "karpathy": "Andrej Karpathy - 前 Tesla AI 总监",
    "ylecun": "Yann LeCun - Meta AI 首席科学家",
    "goodside": "Riley Goodside - Prompt Engineering 专家",
    "AnthropicAI": "Anthropic 官方",

    # AI 工程与应用
    "simonw": "Simon Willison - AI 工具专家",
    "swyx": "Swyx - AI Engineering",
    "levelsio": "Pieter Levels - Indie Hacker",

    # AI 产品与创业
    "naval": "Naval Ravikant - 投资人",
    "pmarca": "Marc Andreessen - a16z",

    # AI 安全与伦理
    "elonmusk": "Elon Musk",
    "sama": "Sam Altman",
}

# ========== 生成 RSS 链接的方法 ==========

def generate_rsshub_url(username):
    """
    使用 RSSHub 生成 Twitter RSS
    需要自建 RSSHub 实例或使用公共实例
    """
    # 公共实例（可能不稳定）
    return f"https://rsshub.app/twitter/user/{username}"


def generate_nitter_url(username):
    """
    使用 Nitter 生成 Twitter RSS
    需要找到可用的 Nitter 实例
    """
    # 可用的 Nitter 实例列表（需要定期更新）
    nitter_instances = [
        "nitter.net",
        "nitter.poast.org",
        "nitter.privacydev.net",
    ]
    return f"https://{nitter_instances[0]}/{username}/rss"


def print_rss_config():
    """打印可直接添加到 rss_sources.py 的配置"""
    print("# ========== 添加到 config/rss_sources.py 的 TWITTER_RSS_SOURCES ==========\n")
    print("TWITTER_RSS_SOURCES = [")

    for username, description in RECOMMENDED_AI_EXPERTS.items():
        rsshub_url = generate_rsshub_url(username)
        print(f'    "{rsshub_url}",  # {description}')

    print("]\n")

    print("# ========== 或者使用 Nitter（如果 RSSHub 不可用） ==========\n")
    print("TWITTER_RSS_SOURCES = [")

    for username, description in RECOMMENDED_AI_EXPERTS.items():
        nitter_url = generate_nitter_url(username)
        print(f'    "{nitter_url}",  # {description}')

    print("]\n")


def check_rss_availability():
    """检查 RSS 源是否可用"""
    import requests
    from config.settings import Settings

    proxies = Settings.get_proxies()

    print("检查 RSS 可用性...\n")

    # 测试几个博主
    test_users = ["karpathy", "sama", "simonw"]

    for username in test_users:
        print(f"\n测试 @{username}:")

        # 测试 RSSHub
        rsshub_url = generate_rsshub_url(username)
        try:
            resp = requests.get(rsshub_url, proxies=proxies, timeout=10)
            if resp.status_code == 200:
                print(f"  ✓ RSSHub 可用: {rsshub_url}")
            else:
                print(f"  ✗ RSSHub 不可用 (状态码: {resp.status_code})")
        except Exception as e:
            print(f"  ✗ RSSHub 连接失败: {str(e)[:50]}")

        # 测试 Nitter
        nitter_url = generate_nitter_url(username)
        try:
            resp = requests.get(nitter_url, proxies=proxies, timeout=10)
            if resp.status_code == 200:
                print(f"  ✓ Nitter 可用: {nitter_url}")
            else:
                print(f"  ✗ Nitter 不可用 (状态码: {resp.status_code})")
        except Exception as e:
            print(f"  ✗ Nitter 连接失败: {str(e)[:50]}")


if __name__ == "__main__":
    import sys

    print("=" * 60)
    print("X/Twitter RSS 配置助手")
    print("=" * 60)

    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check_rss_availability()
    else:
        print("\n生成 RSS 配置代码：\n")
        print_rss_config()

        print("\n使用说明：")
        print("1. 复制上面的配置到 config/rss_sources.py")
        print("2. 运行 'python scripts/add_twitter_rss.py check' 检查哪些源可用")
        print("3. 根据检查结果选择 RSSHub 或 Nitter")
        print("\n注意：")
        print("- 公共 RSSHub/Nitter 实例可能不稳定")
        print("- 建议自建 RSSHub 实例以获得稳定服务")
        print("- RSSHub 部署: https://docs.rsshub.app/install/")
