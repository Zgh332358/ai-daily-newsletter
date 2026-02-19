"""主程序入口"""
import asyncio
from datetime import datetime
from config import RSS_SOURCES, Settings
from core import RSSFetcher, DataProcessor, AICurator, MarkdownGenerator
from utils.logger import get_logger

logger = get_logger(__name__)


async def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("🚀 AI 科技日报生成器启动")
    logger.info("=" * 60)

    try:
        # 统计信息
        stats = {}
        stats['report_mode'] = Settings.get_report_mode()
        stats['report_window_days'] = Settings.get_report_window_days()
        logger.info(f"🗓️ 报表模式: {stats['report_mode']} (窗口 {stats['report_window_days']} 天)")

        # 1. 收集所有 RSS 源
        from config.rss_sources import get_all_sources

        test_mode = False  # 测试模式：先测试优化效果
        if test_mode:
            all_urls = RSS_SOURCES['ai_news'][:5] + RSS_SOURCES['opensource'][:5]
            logger.info("🧪 测试模式：使用 10 个 RSS 源")
        else:
            all_urls = get_all_sources()

        stats['total_sources'] = len(all_urls)
        logger.info(f"📡 RSS 源总数: {len(all_urls)} 个 (专注 AI/大模型)")

        # 2. 抓取 RSS 内容
        logger.info("\n--- 阶段 1: RSS 抓取 ---")
        fetcher = RSSFetcher()
        raw_items = await fetcher.fetch_feeds_async(all_urls)
        rss_items = raw_items
        stats['rss_items'] = len(rss_items)

        # 2.1 可选：直抓 X.com（DrissionPage）
        x_items = []
        if Settings.ENABLE_X_SCRAPER and Settings.X_USERS:
            logger.info("\n--- 阶段 1.5: X.com 抓取（可选） ---")
            try:
                from core.xcom_scraper import XComScraper
            except Exception as e:
                logger.warning(f"未启用 X.com 抓取（缺少依赖或初始化失败）: {str(e)[:120]}")
                logger.warning("如需启用：运行 `setup_twitter_scraper.bat` 安装 DrissionPage，然后在 .env 中设置 ENABLE_X_SCRAPER=true")
            else:
                stats['x_users'] = len(Settings.X_USERS)
                scraper = XComScraper()
                try:
                    x_items = scraper.scrape_multiple_users(
                        Settings.X_USERS,
                        max_tweets_per_user=Settings.X_MAX_TWEETS_PER_USER,
                    )
                finally:
                    scraper.close()

                logger.info(f"✓ X.com 抓取完成: {len(x_items)} 条")
                # 将 X 内容置于前面，避免在后续 MAX_ITEMS_TO_AI 截断时被丢掉
                raw_items = x_items + rss_items
        else:
            raw_items = rss_items
        stats['x_items'] = len(x_items)
        stats['raw_items'] = len(raw_items)

        if not raw_items:
            logger.error("❌ 未抓取到任何内容，程序退出")
            return

        # 3. 数据处理（去重、过滤、清洗）
        logger.info("\n--- 阶段 2: 数据处理 ---")
        processor = DataProcessor()
        processed_items = processor.process_items(raw_items)
        stats['filtered_items'] = len(processed_items)

        if not processed_items:
            logger.error("❌ 过滤后无有效数据，程序退出")
            return

        # 4. AI 筛选
        logger.info("\n--- 阶段 3: AI 内容筛选 ---")
        curator = AICurator()
        curated_items = curator.curate(processed_items)

        if not curated_items:
            logger.error("❌ AI 筛选失败，程序退出")
            return

        # 5. 生成 Markdown
        logger.info("\n--- 阶段 4: 生成 Markdown ---")
        generator = MarkdownGenerator()
        output_file = generator.generate(curated_items, stats)

        # 6. 完成
        logger.info("\n" + "=" * 60)
        logger.info("✅ 日报生成完成！")
        logger.info(f"📄 文件位置: {output_file}")
        logger.info(f"📊 精选内容: {len(curated_items)} 条")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ 程序执行出错: {str(e)}", exc_info=True)
        raise


def run():
    """同步运行入口"""
    asyncio.run(main())


if __name__ == '__main__':
    run()
