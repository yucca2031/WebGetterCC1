#!/usr/bin/env python3
"""
多 URL 批量爬取脚本
允许用户配置多个 SharePoint URL，依次爬取每个 URL 的全部内容
"""

import sys
import os
from pathlib import Path
import logging

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from src.auth_onprem import OnPremSharePointAuthenticator
from downloader_onprem import OnPremSharePointDownloader

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    print("\n╔════════════════════════════════════╗")
    print("║  多 URL SharePoint 批量爬取工具   ║")
    print("╚════════════════════════════════════╝\n")
    
    # 加载环境配置
    load_dotenv()
    
    # 获取要爬取的 URL 列表
    urls = []
    
    print("请输入要爬取的 SharePoint URLs (每行一个，空行结束):")
    print("例如: http://intranet.schk.swirecocacola.com/product-library/\n")
    
    while True:
        url = input("> ").strip()
        if not url:
            break
        urls.append(url)
    
    if not urls:
        print("❌ 未输入任何 URL")
        return False
    
    print(f"\n将爬取 {len(urls)} 个 URL:")
    for i, url in enumerate(urls, 1):
        print(f"  {i}. {url}")
    
    confirm = input("\n确认开始爬取? (y/n): ").lower()
    if confirm != 'y':
        print("已取消")
        return False
    
    # 创建认证器
    auth = OnPremSharePointAuthenticator()
    
    total_files_downloaded = 0
    total_files_failed = 0
    
    # 逐个爬取 URL
    for idx, url in enumerate(urls, 1):
        print(f"\n{'='*60}")
        print(f"【{idx}/{len(urls)}】爬取: {url}")
        print(f"{'='*60}\n")
        
        # 测试连接
        logger.info("测试连接...")
        if not auth.test_connection(url):
            logger.error(f"❌ 连接失败，跳过此 URL")
            continue
        
        # 创建下载器
        downloader = OnPremSharePointDownloader(auth, url)
        
        # 爬取网站
        logger.info("递归爬取网站...")
        files = downloader.crawl_site(max_pages=200)
        
        # 下载文件
        if files:
            logger.info(f"下载 {len(files)} 个文件...")
            downloader.download_all_files(files)
            total_files_downloaded += downloader.download_stats['files_downloaded']
            total_files_failed += downloader.download_stats['files_failed']
        else:
            logger.warning("⚠️ 没有找到可下载的文件")
    
    # 总结
    print(f"\n{'='*60}")
    print("【总体统计】")
    print(f"{'='*60}")
    print(f"✓ 总共下载: {total_files_downloaded} 个文件")
    print(f"✗ 下载失败: {total_files_failed} 个文件")
    print(f"📁 所有文件保存在: {Path('./downloads').absolute()}")
    print(f"\n✅ 完成")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
