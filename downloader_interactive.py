#!/usr/bin/env python3
"""
SharePoint Online 交互式认证下载器
支持 MFA (多因素认证)

用法:
    python downloader_interactive.py --crawl --max-pages 100
    python downloader_interactive.py --download-all
"""

import argparse
import logging
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from src.auth import SharePointAuthenticator
from src.sharepoint_online_client import SharePointOnlineClient
from config.config import SHAREPOINT_SITE_URL, DOWNLOAD_PATH
from dotenv import load_dotenv
from pathlib import Path

# 加载 .env 配置
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('./logs/downloader.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description='SharePoint Online 交互式认证下载器 (支持 MFA)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  递归爬取并下载所有文件:
    python downloader_interactive.py --crawl --max-pages 200
  
  下载所有找到的文件:
    python downloader_interactive.py --download-all
    
  只爬取 (不下载):
    python downloader_interactive.py --crawl --max-pages 50 --verbose
    
  清除认证缓存 (下次需重新登录):
    python downloader_interactive.py --clear-cache
        """
    )
    
    parser.add_argument(
        '--crawl',
        action='store_true',
        help='递归爬取网站找到的所有链接'
    )
    parser.add_argument(
        '--download-all',
        action='store_true',
        help='下载页面上找到的所有文件'
    )
    parser.add_argument(
        '--max-pages',
        type=int,
        default=100,
        help='最大爬取页面数 (默认: 100)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='显示详细日志信息'
    )
    parser.add_argument(
        '--clear-cache',
        action='store_true',
        help='清除认证缓存，下次运行时需重新登录'
    )
    parser.add_argument(
        '--url',
        type=str,
        default=SHAREPOINT_SITE_URL,
        help=f'SharePoint 站点 URL (默认: {SHAREPOINT_SITE_URL})'
    )

    args = parser.parse_args()

    # 创建日志目录
    Path('./logs').mkdir(exist_ok=True)

    logger.info("=" * 60)
    logger.info("SharePoint Online 交互式下载器 (支持 MFA)")
    logger.info("=" * 60)

    # ========== 步骤 1: 交互式认证 ==========
    logger.info("\n📋 步骤 1: 初始化认证...")
    try:
        authenticator = SharePointAuthenticator(use_interactive=True)
        logger.info("✓ 认证器已初始化")
    except ImportError:
        logger.error("❌ MSAL 库未安装")
        logger.info("请运行: pip install msal")
        return 1

    # 处理清除缓存命令
    if args.clear_cache:
        logger.info("清除认证缓存...")
        authenticator.clear_cache()
        logger.info("✓ 缓存已清除，下次运行时需重新登录")
        return 0

    # ========== 步骤 2: 获取访问令牌 (会打开浏览器) ==========
    logger.info("\n🔐 步骤 2: 获取访问令牌...")
    logger.info("📲 请注意: 浏览器将打开，请在浏览器中完成登录")
    logger.info("⚠️  如果需要 MFA，请按照提示完成多因素认证")
    
    access_token = authenticator.get_access_token()
    if not access_token:
        logger.error("❌ 无法获取访问令牌，请检查日志")
        return 1

    logger.info("✓ 成功获得访问令牌")

    # ========== 步骤 3: 创建 SharePoint Online 客户端 ==========
    logger.info("\n📡 步骤 3: 连接 SharePoint Online...")
    try:
        client = SharePointOnlineClient(
            site_url=args.url,
            access_token=access_token
        )
        logger.info(f"✓ 已连接: {args.url}")
    except Exception as e:
        logger.error(f"❌ 连接失败: {e}")
        return 1

    # ========== 步骤 4: 执行操作 ==========
    if args.crawl:
        logger.info(f"\n🕷️  步骤 4: 开始递归爬取 (最多 {args.max_pages} 页)...")
        try:
            stats = client.crawl_site(
                max_pages=args.max_pages,
                verbose=args.verbose
            )
            
            logger.info("\n" + "=" * 60)
            logger.info("🕷️  爬取完成!")
            logger.info("=" * 60)
            logger.info(f"页面已访问: {stats['pages_crawled']}")
            logger.info(f"页面失败: {stats['pages_failed']}")
            logger.info(f"文件已发现: {stats['total_files']}")
            
            # 下载所有找到的文件
            if stats.get('documents'):
                logger.info("\n💾 步骤 5: 下载所有找到的文件...")
                
                # 创建下载目录
                Path(DOWNLOAD_PATH).mkdir(parents=True, exist_ok=True)
                
                success_count = 0
                failed_count = 0
                
                for idx, doc in enumerate(stats['documents'], 1):
                    doc_url = doc['url']
                    doc_text = doc['text']
                    
                    # 生成安全的文件名
                    filename = doc_text or f"document_{idx}"
                    
                    # 从 URL 获取扩展名
                    if '.' in doc_url.split('/')[-1]:
                        ext = '.' + doc_url.split('/')[-1].split('.')[-1].split('?')[0]
                        if len(ext) <= 5:  # 合理的扩展名长度
                            filename = filename if filename.endswith(ext) else filename + ext
                    
                    # 替换不安全字符
                    for char in '<>:"|?*':
                        filename = filename.replace(char, '_')
                    
                    save_path = Path(DOWNLOAD_PATH) / filename
                    
                    logger.info(f"[{idx}/{len(stats['documents'])}] 下载: {doc_text}")
                    
                    if client.download_file(doc_url, filename, str(save_path)):
                        success_count += 1
                    else:
                        failed_count += 1
                
                logger.info("\n" + "=" * 60)
                logger.info("📦 下载完成!")
                logger.info("=" * 60)
                logger.info(f"✓ 成功: {success_count}")
                logger.info(f"✗ 失败: {failed_count}")
                logger.info(f"💾 保存位置: {Path(DOWNLOAD_PATH).absolute()}")
            else:
                logger.info("ℹ️  未发现任何文档")
            
        except Exception as e:
            logger.error(f"❌ 爬取失败: {e}")
            import traceback
            traceback.print_exc()
            return 1

    elif args.download_all:
        logger.info("\n📥 步骤 4: 获取页面上的所有文件...")
        try:
            page_content = client.get_page_content(args.url)
            if not page_content:
                logger.error("❌ 无法获取页面内容")
                return 1
            
            # 使用 SharePoint 客户端的链接提取
            links = client.extract_links(page_content)
            documents = links.get('documents', [])
            
            logger.info(f"✓ 找到 {len(documents)} 个文件")
            
            if documents:
                # 创建下载目录
                Path(DOWNLOAD_PATH).mkdir(parents=True, exist_ok=True)
                
                # 下载所有文件
                logger.info("\n💾 步骤 5: 下载文件...")
                
                success_count = 0
                failed_count = 0
                
                for idx, doc in enumerate(documents, 1):
                    doc_url = doc['url']
                    doc_text = doc['text']
                    
                    filename = doc_text or f"document_{idx}"
                    
                    # 从 URL 获取扩展名
                    if '.' in doc_url.split('/')[-1]:
                        ext = '.' + doc_url.split('/')[-1].split('.')[-1].split('?')[0]
                        if len(ext) <= 5:
                            filename = filename if filename.endswith(ext) else filename + ext
                    
                    # 替换不安全字符
                    for char in '<>:"|?*':
                        filename = filename.replace(char, '_')
                    
                    save_path = Path(DOWNLOAD_PATH) / filename
                    
                    logger.info(f"[{idx}/{len(documents)}] 下载: {doc_text}")
                    
                    if client.download_file(doc_url, filename, str(save_path)):
                        success_count += 1
                    else:
                        failed_count += 1
                
                logger.info("\n" + "=" * 60)
                logger.info("📦 下载完成!")
                logger.info("=" * 60)
                logger.info(f"✓ 成功: {success_count}")
                logger.info(f"✗ 失败: {failed_count}")
                logger.info(f"💾 保存位置: {Path(DOWNLOAD_PATH).absolute()}")
            
        except Exception as e:
            logger.error(f"❌ 下载失败: {e}")
            import traceback
            traceback.print_exc()
            return 1

    else:
        # 默认: 只连接测试
        logger.info("\n✓ 连接成功!")
        logger.info("使用 --crawl 来递归爬取网站")
        logger.info("使用 --download-all 来下载首页的所有文件")

    logger.info("\n" + "=" * 60)
    logger.info("✅ 完成")
    logger.info("=" * 60)
    return 0


if __name__ == '__main__':
    sys.exit(main())
