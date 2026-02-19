"""
Twitter 高级爬虫模块
使用 DrissionPage + htmlrag + 正则表达式
"""
from DrissionPage import ChromiumPage
from datetime import datetime
import time
import re
from typing import List, Dict, Optional

try:
    from htmlrag import clean_html
    HTMLRAG_AVAILABLE = True
except ImportError:
    HTMLRAG_AVAILABLE = False
    print("⚠️ htmlrag 未安装，将使用基础 HTML 清洗")


class TwitterScraperAdvanced:
    """Twitter 高级爬虫（DrissionPage + htmlrag + 正则）"""
    
    def __init__(self, use_nitter=True, nitter_instance="https://nitter.net"):
        """
        初始化爬虫
        
        Args:
            use_nitter: 是否使用 Nitter（推荐，不需要登录）
            nitter_instance: Nitter 实例地址
        """
        self.use_nitter = use_nitter
        self.nitter_instance = nitter_instance
        self.page = None
        
    def init_browser(self):
        """初始化浏览器"""
        if not self.page:
            print("🌐 正在启动浏览器...")
            self.page = ChromiumPage()
            print("✓ 浏览器已启动")
    
    def scrape_user_tweets(self, username: str, max_tweets: int = 20) -> List[Dict]:
        """
        爬取指定用户的推文
        
        Args:
            username: Twitter 用户名（不含 @）
            max_tweets: 最大推文数量
            
        Returns:
            推文列表
        """
        self.init_browser()
        
        # 构建 URL
        if self.use_nitter:
            url = f"{self.nitter_instance}/{username}"
        else:
            url = f"https://twitter.com/{username}"
        
        print(f"📡 正在访问: {url}")
        
        try:
            self.page.get(url, timeout=15)
            time.sleep(3)  # 等待页面加载
            
            # 获取页面 HTML
            html_content = self.page.html
            
            # 使用 htmlrag 清洗 HTML（如果可用）
            if HTMLRAG_AVAILABLE:
                cleaned_html = clean_html(html_content)
                print("✓ HTML 已清洗（htmlrag）")
            else:
                cleaned_html = self._basic_clean_html(html_content)
                print("✓ HTML 已清洗（基础方法）")
            
            # 提取推文
            if self.use_nitter:
                tweets = self._extract_nitter_tweets(cleaned_html, username, max_tweets)
            else:
                tweets = self._extract_twitter_tweets(cleaned_html, username, max_tweets)
            
            print(f"✓ 成功提取 {len(tweets)} 条推文")
            return tweets
            
        except Exception as e:
            print(f"✗ 爬取失败: {str(e)}")
            return []
    
    def _basic_clean_html(self, html: str) -> str:
        """基础 HTML 清洗（当 htmlrag 不可用时）"""
        # 移除 script 和 style 标签
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
        
        # 移除注释
        html = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
        
        return html
    
    def _extract_nitter_tweets(self, html: str, username: str, max_tweets: int) -> List[Dict]:
        """
        从 Nitter 页面提取推文（使用正则表达式）
        
        Args:
            html: 清洗后的 HTML
            username: 用户名
            max_tweets: 最大推文数
            
        Returns:
            推文列表
        """
        tweets = []
        
        # 使用 DOM 选择器（更可靠）
        try:
            tweet_elements = self.page.eles('.timeline-item')[:max_tweets]
            
            for i, tweet_elem in enumerate(tweet_elements, 1):
                try:
                    tweet_data = self._extract_nitter_tweet_from_element(tweet_elem, username)
                    if tweet_data:
                        tweets.append(tweet_data)
                        print(f"  ✓ 提取推文 {i}/{max_tweets}")
                except Exception as e:
                    print(f"  ✗ 提取推文 {i} 失败: {str(e)}")
                    continue
        except Exception as e:
            print(f"✗ DOM 提取失败，尝试正则表达式: {str(e)}")
            # 降级到正则表达式
            tweets = self._extract_nitter_tweets_regex(html, username, max_tweets)
        
        return tweets
    
    def _extract_nitter_tweet_from_element(self, tweet_elem, username: str) -> Optional[Dict]:
        """从 Nitter 推文元素提取数据"""
        try:
            # 提取推文文本
            text_elem = tweet_elem.ele('.tweet-content', timeout=1)
            text = text_elem.text if text_elem else ''
            
            if not text:
                return None
            
            # 提取推文链接
            link_elem = tweet_elem.ele('.tweet-link', timeout=1)
            tweet_link = ''
            if link_elem:
                href = link_elem.attr('href')
                if href:
                    # 转换为 Twitter 官方链接
                    tweet_link = f"https://twitter.com{href}"
            
            # 提取时间
            time_elem = tweet_elem.ele('.tweet-date a', timeout=1)
            pub_date = ''
            if time_elem:
                time_text = time_elem.attr('title')
                if time_text:
                    pub_date = time_text
            
            # 构建数据
            return {
                'title': text[:100] + ('...' if len(text) > 100 else ''),
                'summary': text,
                'link': tweet_link,
                'pub_date': pub_date,
                'author': username,
                'source': f'twitter.com/{username}'
            }
            
        except Exception as e:
            return None
    
    def _extract_nitter_tweets_regex(self, html: str, username: str, max_tweets: int) -> List[Dict]:
        """
        使用正则表达式从 Nitter HTML 提取推文（降级方案）
        
        Args:
            html: HTML 内容
            username: 用户名
            max_tweets: 最大推文数
            
        Returns:
            推文列表
        """
        tweets = []
        
        # 正则模式：提取推文内容
        # Nitter 的推文通常在 <div class="tweet-content"> 中
        tweet_pattern = r'<div class="tweet-content[^"]*"[^>]*>(.*?)</div>'
        tweet_matches = re.findall(tweet_pattern, html, re.DOTALL)
        
        # 正则模式：提取推文链接
        link_pattern = r'<a class="tweet-link"[^>]*href="([^"]+)"'
        link_matches = re.findall(link_pattern, html)
        
        # 正则模式：提取时间
        time_pattern = r'<span class="tweet-date"[^>]*>.*?title="([^"]+)"'
        time_matches = re.findall(time_pattern, html)
        
        # 组合数据
        for i in range(min(len(tweet_matches), max_tweets)):
            try:
                # 清理 HTML 标签
                text = re.sub(r'<[^>]+>', '', tweet_matches[i])
                text = text.strip()
                
                if not text:
                    continue
                
                # 获取链接
                tweet_link = ''
                if i < len(link_matches):
                    href = link_matches[i]
                    tweet_link = f"https://twitter.com{href}"
                
                # 获取时间
                pub_date = ''
                if i < len(time_matches):
                    pub_date = time_matches[i]
                
                tweets.append({
                    'title': text[:100] + ('...' if len(text) > 100 else ''),
                    'summary': text,
                    'link': tweet_link,
                    'pub_date': pub_date,
                    'author': username,
                    'source': f'twitter.com/{username}'
                })
                
                print(f"  ✓ 正则提取推文 {i+1}/{max_tweets}")
                
            except Exception as e:
                print(f"  ✗ 正则提取推文 {i+1} 失败: {str(e)}")
                continue
        
        return tweets
    
    def _extract_twitter_tweets(self, html: str, username: str, max_tweets: int) -> List[Dict]:
        """
        从 Twitter 官方页面提取推文（需要登录，不推荐）
        
        Args:
            html: 清洗后的 HTML
            username: 用户名
            max_tweets: 最大推文数
            
        Returns:
            推文列表
        """
        # Twitter 官方页面需要登录，这里只是占位符
        print("⚠️ Twitter 官方页面需要登录，建议使用 Nitter")
        return []
    
    def scrape_multiple_users(self, usernames: List[str], max_tweets_per_user: int = 10) -> List[Dict]:
        """
        爬取多个用户的推文
        
        Args:
            usernames: 用户名列表
            max_tweets_per_user: 每个用户的最大推文数
            
        Returns:
            所有推文列表
        """
        all_tweets = []
        
        for username in usernames:
            print(f"\n{'='*70}")
            print(f"正在爬取 @{username}...")
            print(f"{'='*70}")
            
            tweets = self.scrape_user_tweets(username, max_tweets_per_user)
            all_tweets.extend(tweets)
            
            print(f"✓ @{username}: {len(tweets)} 条推文")
            
            # 避免被限流
            time.sleep(2)
        
        return all_tweets
    
    def close(self):
        """关闭浏览器"""
        if self.page:
            print("🔒 正在关闭浏览器...")
            self.page.quit()
            self.page = None
            print("✓ 浏览器已关闭")


# 使用示例
if __name__ == "__main__":
    print("=" * 70)
    print("Twitter 高级爬虫测试")
    print("=" * 70)
    print()
    
    # 创建爬虫实例
    scraper = TwitterScraperAdvanced(use_nitter=True)
    
    # 测试单个用户
    print("测试用户: @sama")
    tweets = scraper.scrape_user_tweets("sama", max_tweets=5)
    
    print(f"\n{'='*70}")
    print(f"获取到 {len(tweets)} 条推文：")
    print(f"{'='*70}")
    
    for i, tweet in enumerate(tweets, 1):
        print(f"\n{i}. {tweet['title']}")
        print(f"   链接: {tweet['link']}")
        print(f"   时间: {tweet['pub_date']}")
    
    scraper.close()
    
    print(f"\n{'='*70}")
    print("测试完成")
    print(f"{'='*70}")
