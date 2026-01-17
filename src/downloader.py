"""
文件下载管理模块
处理文件和附件的下载、保存
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import unquote
from config.config import DOWNLOAD_PATH, MAX_WORKERS
from src.sharepoint_client import SharePointClient

logger = logging.getLogger(__name__)


class FileDownloadManager:
    """文件下载管理器"""

    def __init__(self, client: SharePointClient, base_path: str = DOWNLOAD_PATH):
        self.client = client
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.download_stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "skipped": 0
        }

    def _safe_filename(self, filename: str) -> str:
        """
        获取安全的文件名
        Args:
            filename: 原始文件名
        Returns:
            安全的文件名
        """
        # URL解码
        filename = unquote(filename)

        # 移除不安全的字符
        invalid_chars = '<>:"|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')

        return filename.strip()

    def _ensure_directory(self, directory: Path) -> bool:
        """
        确保目录存在
        Args:
            directory: 目录路径
        Returns:
            是否成功
        """
        try:
            directory.mkdir(parents=True, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"✗ 创建目录失败 {directory}: {e}")
            return False

    def download_file(self, file_id: str, file_name: str,
                     save_path: Optional[Path] = None) -> bool:
        """
        下载单个文件
        Args:
            file_id: 文件ID
            file_name: 文件名
            save_path: 保存路径（可选）
        Returns:
            是否下载成功
        """
        try:
            if save_path is None:
                save_path = self.base_path / self._safe_filename(file_name)
            else:
                save_path = Path(save_path)

            # 确保目录存在
            if not self._ensure_directory(save_path.parent):
                return False

            # 检查文件是否已存在
            if save_path.exists():
                logger.debug(f"⊘ 文件已存在，跳过: {save_path}")
                self.download_stats["skipped"] += 1
                return True

            # 下载文件
            content = self.client.download_file(file_id)
            if content is None:
                logger.error(f"✗ 下载文件失败: {file_name}")
                self.download_stats["failed"] += 1
                return False

            # 保存文件
            with open(save_path, 'wb') as f:
                f.write(content)

            logger.info(f"✓ 下载成功: {save_path}")
            self.download_stats["success"] += 1
            return True

        except Exception as e:
            logger.error(f"✗ 保存文件失败 {file_name}: {e}")
            self.download_stats["failed"] += 1
            return False

    def download_files_from_drive(self, folder_id: str = "root",
                                 save_dir: Optional[Path] = None) -> int:
        """
        下载驱动器中的所有文件
        Args:
            folder_id: 文件夹ID
            save_dir: 保存目录
        Returns:
            下载的文件数
        """
        if save_dir is None:
            save_dir = self.base_path / "Documents"

        try:
            files = self.client.get_files_in_drive(folder_id)
            count = 0

            for file_info in files:
                # 区分文件和文件夹
                if "folder" in file_info:
                    # 递归处理文件夹
                    subfolder_path = save_dir / self._safe_filename(file_info.get("name", ""))
                    count += self.download_files_from_drive(
                        file_info["id"],
                        subfolder_path
                    )
                else:
                    # 下载文件
                    file_id = file_info.get("id")
                    file_name = file_info.get("name", "unknown")
                    file_path = save_dir / self._safe_filename(file_name)

                    if self.download_file(file_id, file_name, file_path):
                        count += 1

            return count

        except Exception as e:
            logger.error(f"✗ 下载驱动器文件失败: {e}")
            return 0

    def download_attachments(self, list_id: str, item_id: str,
                            save_dir: Optional[Path] = None) -> int:
        """
        下载列表项的附件
        Args:
            list_id: 列表ID
            item_id: 项目ID
            save_dir: 保存目录
        Returns:
            下载的附件数
        """
        if save_dir is None:
            save_dir = self.base_path / "Attachments"

        try:
            attachments = self.client.get_attachments(list_id, item_id)
            count = 0

            for attachment in attachments:
                # SharePoint 附件通过特殊URL下载
                attachment_url = attachment.get("@microsoft.graph.downloadUrl")
                if not attachment_url:
                    logger.warning(f"✗ 附件没有下载URL: {attachment.get('name')}")
                    continue

                file_name = attachment.get("name", "unknown")
                file_path = save_dir / self._safe_filename(file_name)

                if self._download_from_url(attachment_url, file_path):
                    count += 1
                    self.download_stats["success"] += 1
                else:
                    self.download_stats["failed"] += 1

            return count

        except Exception as e:
            logger.error(f"✗ 下载附件失败: {e}")
            return 0

    def _download_from_url(self, url: str, save_path: Path) -> bool:
        """
        从URL下载文件
        Args:
            url: 文件URL
            save_path: 保存路径
        Returns:
            是否成功
        """
        try:
            # 确保目录存在
            if not self._ensure_directory(save_path.parent):
                return False

            # 检查文件是否已存在
            if save_path.exists():
                logger.debug(f"⊘ 文件已存在，跳过: {save_path}")
                self.download_stats["skipped"] += 1
                return True

            # 下载文件
            import requests
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            with open(save_path, 'wb') as f:
                f.write(response.content)

            logger.info(f"✓ 下载成功: {save_path}")
            return True

        except Exception as e:
            logger.error(f"✗ 从URL下载失败 {url}: {e}")
            return False

    def download_pages(self, save_dir: Optional[Path] = None) -> int:
        """
        下载所有页面内容
        Args:
            save_dir: 保存目录
        Returns:
            下载的页面数
        """
        if save_dir is None:
            save_dir = self.base_path / "Pages"

        try:
            self._ensure_directory(save_dir)
            pages = self.client.get_all_pages()
            count = 0

            for page in pages:
                page_id = page.get("id")
                page_name = page.get("title", "untitled")

                # 获取页面详细内容
                page_content = self.client.get_page_content(page_id)
                if not page_content:
                    self.download_stats["failed"] += 1
                    continue

                # 保存为HTML文件
                file_name = self._safe_filename(f"{page_name}.html")
                file_path = save_dir / file_name

                try:
                    html_content = self._generate_html_from_page(page_content)
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(html_content)

                    logger.info(f"✓ 下载页面: {file_path}")
                    self.download_stats["success"] += 1
                    count += 1

                except Exception as e:
                    logger.error(f"✗ 保存页面失败 {page_name}: {e}")
                    self.download_stats["failed"] += 1

            return count

        except Exception as e:
            logger.error(f"✗ 下载页面失败: {e}")
            return 0

    @staticmethod
    def _generate_html_from_page(page_data: Dict) -> str:
        """
        从页面数据生成HTML
        Args:
            page_data: 页面数据
        Returns:
            HTML内容
        """
        title = page_data.get("title", "Untitled")
        description = page_data.get("description", "")
        content = page_data.get("webPartData", {})

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <meta name="description" content="{description}">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        .metadata {{ color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="metadata">
        <p>Created: {page_data.get("createdDateTime", "")}</p>
        <p>Last Modified: {page_data.get("lastModifiedDateTime", "")}</p>
    </div>
    <hr>
    <div id="content">
        <p>{description}</p>
    </div>
</body>
</html>"""

        return html

    def download_all(self) -> Dict:
        """
        下载所有内容（文档、附件、页面）
        Returns:
            下载统计信息
        """
        logger.info("=" * 50)
        logger.info("开始下载所有SharePoint内容")
        logger.info("=" * 50)

        # 重置统计
        self.download_stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "skipped": 0
        }

        try:
            # 下载文档
            logger.info("\n[1/3] 下载文档...")
            doc_count = self.download_files_from_drive()
            self.download_stats["total"] += doc_count

            # 下载页面
            logger.info("\n[2/3] 下载页面...")
            page_count = self.download_pages()
            self.download_stats["total"] += page_count

            # 下载附件
            logger.info("\n[3/3] 下载附件...")
            lists = self.client.get_lists()
            for list_info in lists:
                list_id = list_info.get("id")
                list_name = list_info.get("displayName", "Unknown")

                items = self.client.get_items_from_list(list_id)
                for item in items:
                    item_id = item.get("id")
                    attachment_dir = self.base_path / "Attachments" / self._safe_filename(list_name)
                    attach_count = self.download_attachments(list_id, item_id, attachment_dir)
                    self.download_stats["total"] += attach_count

        except Exception as e:
            logger.error(f"✗ 下载过程出错: {e}")

        logger.info("\n" + "=" * 50)
        logger.info("下载完成！")
        logger.info("=" * 50)
        logger.info(f"总计: {self.download_stats['total']}")
        logger.info(f"成功: {self.download_stats['success']}")
        logger.info(f"失败: {self.download_stats['failed']}")
        logger.info(f"跳过: {self.download_stats['skipped']}")
        logger.info(f"下载位置: {self.base_path}")
        logger.info("=" * 50)

        return self.download_stats
