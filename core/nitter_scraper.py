"""Nitter 爬虫模块（使用 DrissionPage）"""
from DrissionPage import ChromiumPage
from datetime import datetime
import time
import re

class NitterScraper:
    """Nitter 爬虫（不需要登录）"""
    
    def __init__(self, nitter_instance="https://nitter.net"):
        """
        初始化爬虫
        
        Args:
            nitter_instance: Nitter 实例地址
        """
        self.nitter_instance = nitter_instance
        self.page = None
    
    def init_browser(self):
        """初始化浏览器"""
        if not self.page:
            self.page = ChromiumPage()
    
    def scrape_user_tweets(self, username, max_tweets=20):
        """
        爬取指定用户的推文
        
        Args:
            username: Twitter 用户名（不含 @）
            max_tweets: 最大推文数量
            
        Returns:
            推文列表
        """
        self.init_browser()
        
        url = f"{self.nitter_instance}/{username}"
        print(f"正在访问: {url}")
        
        try:
            self.page.get(url, timeout=15)
            time.sleep(2)  # 等待页面加载
            
            tweets = []
            
            # Nitter 的推文容器
            tweet_elements = self.page.eles('.timeline-item')
            
            for i, tweet_elem in enumerate(tweet_elements[:max_tweets]):
                try:
                    tweet_data = self._extract_tweet_data(tweet_elem, username)
                    if tweet_data:
                        tweets.append(tweet_data)
                        print(f"  ✓ 提取推文 {i+1}/{max_tweets}")
                except Exception as e:
                    print(f"  ✗ 提取失败: {str(e)}")
                    continue
            
            print(f"✓ 成功提取 {len(tweets)} 条推文")
            return tweets
            
        except Exception as e:
            print(f"✗ 爬取失败: {str(e)}")
            return []
    
    def _extract_tweet_data(self, tweet_elem, username):
        """
        从推文元素中提取数据
        
        Args:
            tweet_elem: 推文 DOM 元素
            username: 用户名
            
        Returns:
            推文数据字典
        """
        try:
            # 提取推文文本
            text_elem = tweet_elem.ele('.tweet-content')
            text = text_elem.text if text_elem else ''
            
            if not text:
                return None
            
            # 提取推文链接
            link_elem = tweet_elem.ele('.tweet-link')
            tweet_link = ''
            if link_elem:
                href = link_elem.attr('href')
                if href:
                    # 转换为 Twitter 官方链接
                    tweet_link = f"https://twitter.com{href}"
            
            # 提取时间
            time_elem = tweet_elem.ele('.tweet-date a')
            pub_date = ''
            if time_elem:
                time_text = time_elem.attr('title')
                if time_text:
                    pub_date = self._parse_date(time_text)
            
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
            print(f"    提取数据失败: {str(e)}")
            return None
    
    def _parse_date(self, date_str):
        """
        解析日期字符串
        
        Args:
            date_str: 日期字符串
            
        Returns:
            格式化的日期字符串
        """
        try:
            # Nitter 的日期格式：Feb 12, 2026 · 10:30 AM UTC
            # 简单处理，返回原始字符串
            return date_str
        except:
            return datetime.now().strftime('%Y-%m-%d')
    
    def scrape_multiple_users(self, usernames, max_tweets_per_user=10):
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
            print(f"\n正在爬取 @{username}...")
            tweets = self.scrape_user_tweets(username, max_tweets_per_user)
            all_tweets.extend(tweets)
            
            # 避免被限流
            time.sleep(2)
        
        return all_tweets
    
    def close(self):
        """关闭浏览器"""
        if self.page:
            self.page.quit()
            self.page = None


# 使用示例
if __name__ == "__main__":
    scraper = NitterScraper()
    
    # 测试单个用户
    tweets = scraper.scrape_user_tweets("sama", max_tweets=5)
    
    print(f"\n获取到 {len(tweets)} 条推文：")
    for i, tweet in enumerate(tweets, 1):
        print(f"\n{i}. {tweet['title']}")
        print(f"   链接: {tweet['link']}")
        print(f"   时间: {tweet['pub_date']}")
    
    scraper.close()
