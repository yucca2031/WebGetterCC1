"""
SharePoint 下载器 - 主应用程序
"""

import sys
import logging
import argparse
from pathlib import Path
from typing import Optional

# 创建日志目录（如果不存在）
Path('./logs').mkdir(exist_ok=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('./logs/sharepoint_downloader.log'),
        logging.StreamHandler()
    ]
)

# 创建日志目录
Path('./logs').mkdir(exist_ok=True)

logger = logging.getLogger(__name__)

from config.config import DOWNLOAD_PATH
from src.auth import SharePointAuthenticator
from src.sharepoint_client import SharePointClient
from src.downloader import FileDownloadManager


class SharePointDownloaderApp:
    """SharePoint 下载器应用"""

    def __init__(self, use_interactive: bool = False):
        self.authenticator = SharePointAuthenticator(use_interactive=use_interactive)
        self.client = None
        self.downloader = None
        self.use_interactive = use_interactive

    def initialize(self) -> bool:
        """
        初始化应用
        Returns:
            是否初始化成功
        """
        logger.info("初始化应用...")

        # 获取访问令牌
        if not self.authenticator.get_access_token():
            logger.error("✗ 无法获取访问令牌，请检查Azure AD配置")
            return False

        # 创建SharePoint客户端
        self.client = SharePointClient(self.authenticator)

        # 获取站点ID
        if not self.client.get_site_id():
            logger.error("✗ 无法获取SharePoint站点信息")
            return False

        # 创建下载管理器
        self.downloader = FileDownloadManager(self.client)

        logger.info("✓ 应用初始化成功")
        return True

    def download_documents(self):
        """下载所有文档"""
        if not self.downloader:
            logger.error("✗ 应用未初始化")
            return

        logger.info("\n开始下载文档...")
        count = self.downloader.download_files_from_drive()
        logger.info(f"✓ 成功下载 {count} 个文档")

    def download_pages(self):
        """下载所有页面"""
        if not self.downloader:
            logger.error("✗ 应用未初始化")
            return

        logger.info("\n开始下载页面...")
        count = self.downloader.download_pages()
        logger.info(f"✓ 成功下载 {count} 个页面")

    def download_attachments(self):
        """下载所有附件"""
        if not self.client or not self.downloader:
            logger.error("✗ 应用未初始化")
            return

        logger.info("\n开始下载附件...")
        try:
            lists = self.client.get_lists()
            total_count = 0

            for list_info in lists:
                list_id = list_info.get("id")
                list_name = list_info.get("displayName", "Unknown")

                items = self.client.get_items_from_list(list_id)
                for item in items:
                    item_id = item.get("id")
                    attachment_dir = Path(DOWNLOAD_PATH) / "Attachments" / self.downloader._safe_filename(list_name)
                    count = self.downloader.download_attachments(list_id, item_id, attachment_dir)
                    total_count += count

            logger.info(f"✓ 成功下载 {total_count} 个附件")

        except Exception as e:
            logger.error(f"✗ 下载附件失败: {e}")

    def download_all(self):
        """下载所有内容"""
        if not self.downloader:
            logger.error("✗ 应用未初始化")
            return

        self.downloader.download_all()

    def list_sites(self):
        """列出所有站点"""
        if not self.client:
            logger.error("✗ 应用未初始化")
            return

        logger.info("SharePoint 站点信息:")
        logger.info(f"站点 ID: {self.client.site_id}")
        logger.info(f"Drive ID: {self.client.drive_id}")

    def list_lists(self):
        """列出所有列表"""
        if not self.client:
            logger.error("✗ 应用未初始化")
            return

        logger.info("\n列表列表:")
        lists = self.client.get_lists()
        for i, list_info in enumerate(lists, 1):
            logger.info(f"{i}. {list_info.get('displayName')} (ID: {list_info.get('id')})")

    def list_pages(self):
        """列出所有页面"""
        if not self.client:
            logger.error("✗ 应用未初始化")
            return

        logger.info("\n页面列表:")
        pages = self.client.get_all_pages()
        for i, page in enumerate(pages, 1):
            logger.info(f"{i}. {page.get('title')} (ID: {page.get('id')})")

    def list_files(self):
        """列出所有文件"""
        if not self.client:
            logger.error("✗ 应用未初始化")
            return

        logger.info("\n文件列表:")
        files = self.client.get_files_in_drive()
        for i, file_info in enumerate(files, 1):
            file_type = "📁 文件夹" if "folder" in file_info else "📄 文件"
            logger.info(f"{i}. [{file_type}] {file_info.get('name')} (ID: {file_info.get('id')})")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='SharePoint 页面和文档附件下载器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py --download-all              # 下载所有内容
  python main.py --list-pages                # 列出所有页面
  python main.py --download-documents        # 仅下载文档
  python main.py --interactive --download-all # 使用个人账户登录后下载

认证模式:
  默认: 使用应用级别认证 (需要 CLIENT_ID + CLIENT_SECRET)
  --interactive: 使用个人用户认证 (需要 CLIENT_ID + 浏览器登录)
        """
    )

    # 认证相关参数
    parser.add_argument('--interactive', action='store_true',
                       help='使用个人用户认证（在浏览器中登录），而不是应用认证')
    parser.add_argument('--logout', action='store_true',
                       help='清除已保存的登录信息（下次登录时需要重新输入）')

    # 下载相关参数
    parser.add_argument('--download-all', action='store_true',
                       help='下载所有内容（文档、页面、附件）')
    parser.add_argument('--download-documents', action='store_true',
                       help='下载所有文档')
    parser.add_argument('--download-pages', action='store_true',
                       help='下载所有页面')
    parser.add_argument('--download-attachments', action='store_true',
                       help='下载所有附件')
    
    # 列表相关参数
    parser.add_argument('--list-sites', action='store_true',
                       help='列出站点信息')
    parser.add_argument('--list-lists', action='store_true',
                       help='列出所有列表')
    parser.add_argument('--list-pages', action='store_true',
                       help='列出所有页面')
    parser.add_argument('--list-files', action='store_true',
                       help='列出所有文件')

    args = parser.parse_args()

    # 创建应用实例
    app = SharePointDownloaderApp(use_interactive=args.interactive)

    # 初始化应用
    if not app.initialize():
        logger.error("✗ 应用初始化失败，请检查配置")
        sys.exit(1)

    # 处理logout命令
    if args.logout:
        logger.info("清除登录信息...")
        app.authenticator.clear_cache()
        logger.info("✓ 已清除，下次运行时需要重新登录")
        sys.exit(0)

    # 处理命令
    if args.download_all:
        app.download_all()
    elif args.download_documents:
        app.download_documents()
    elif args.download_pages:
        app.download_pages()
    elif args.download_attachments:
        app.download_attachments()
    elif args.list_sites:
        app.list_sites()
    elif args.list_lists:
        app.list_lists()
    elif args.list_pages:
        app.list_pages()
    elif args.list_files:
        app.list_files()
    else:
        # 如果没有指定任何选项，显示帮助信息
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()
