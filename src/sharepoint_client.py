"""
SharePoint 客户端模块
与 Microsoft Graph API 交互
"""

import requests
import logging
from typing import List, Dict, Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config.config import (
    GRAPH_API_ENDPOINT,
    SHAREPOINT_SITE_URL,
    MAX_RETRIES,
    RETRY_DELAY,
    PROXY
)
from src.auth import SharePointAuthenticator

logger = logging.getLogger(__name__)


class SharePointClient:
    """SharePoint API 客户端"""

    def __init__(self, authenticator: SharePointAuthenticator):
        self.authenticator = authenticator
        self.session = self._create_session()
        self.site_id = None
        self.drive_id = None

    def _create_session(self) -> requests.Session:
        """创建带重试机制的会话"""
        session = requests.Session()

        retry_strategy = Retry(
            total=MAX_RETRIES,
            backoff_factor=RETRY_DELAY,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)

        if PROXY:
            session.proxies = {"https": PROXY, "http": PROXY}

        return session

    def _get_headers(self) -> dict:
        """获取请求头"""
        return self.authenticator.get_auth_headers()

    def get_site_id(self) -> Optional[str]:
        """
        获取SharePoint站点ID
        Returns:
            站点ID 或 None
        """
        try:
            # 从URL解析站点
            url = f"{GRAPH_API_ENDPOINT}/sites/root"
            headers = self._get_headers()

            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            site_data = response.json()
            self.site_id = site_data.get("id")

            logger.info(f"✓ 获取站点ID: {self.site_id}")
            return self.site_id

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取站点ID失败: {e}")
            return None

    def get_drive_id(self) -> Optional[str]:
        """
        获取SharePoint Drive ID (文档库)
        Returns:
            Drive ID 或 None
        """
        try:
            if not self.site_id:
                self.get_site_id()

            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/drives"
            headers = self._get_headers()

            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            drives = response.json().get("value", [])
            if drives:
                self.drive_id = drives[0]["id"]
                logger.info(f"✓ 获取Drive ID: {self.drive_id}")
                return self.drive_id
            else:
                logger.warning("✗ 未找到任何驱动器")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取Drive ID失败: {e}")
            return None

    def get_lists(self) -> List[Dict]:
        """
        获取所有列表
        Returns:
            列表数据
        """
        try:
            if not self.site_id:
                self.get_site_id()

            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/lists"
            headers = self._get_headers()

            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            lists = response.json().get("value", [])
            logger.info(f"✓ 获取 {len(lists)} 个列表")
            return lists

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取列表失败: {e}")
            return []

    def get_items_from_list(self, list_id: str) -> List[Dict]:
        """
        获取列表中的所有项目
        Args:
            list_id: 列表ID
        Returns:
            项目列表
        """
        try:
            if not self.site_id:
                self.get_site_id()

            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/lists/{list_id}/items"
            headers = self._get_headers()

            all_items = []
            while url:
                response = self.session.get(url, headers=headers, timeout=10)
                response.raise_for_status()

                data = response.json()
                all_items.extend(data.get("value", []))

                # 处理分页
                url = data.get("@odata.nextLink")

            logger.info(f"✓ 获取 {len(all_items)} 个项目")
            return all_items

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取列表项目失败: {e}")
            return []

    def get_attachments(self, list_id: str, item_id: str) -> List[Dict]:
        """
        获取列表项的附件
        Args:
            list_id: 列表ID
            item_id: 项目ID
        Returns:
            附件列表
        """
        try:
            if not self.site_id:
                self.get_site_id()

            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/lists/{list_id}/items/{item_id}/attachments"
            headers = self._get_headers()

            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            attachments = response.json().get("value", [])
            logger.debug(f"✓ 获取项目 {item_id} 的 {len(attachments)} 个附件")
            return attachments

        except requests.exceptions.RequestException as e:
            logger.debug(f"✗ 获取附件失败: {e}")
            return []

    def get_files_in_drive(self, folder_id: str = "root") -> List[Dict]:
        """
        获取驱动器中的所有文件
        Args:
            folder_id: 文件夹ID，默认为根目录
        Returns:
            文件列表
        """
        try:
            if not self.drive_id:
                self.get_drive_id()

            url = f"{GRAPH_API_ENDPOINT}/drives/{self.drive_id}/items/{folder_id}/children"
            headers = self._get_headers()

            all_files = []
            while url:
                response = self.session.get(url, headers=headers, timeout=10)
                response.raise_for_status()

                data = response.json()
                all_files.extend(data.get("value", []))

                # 处理分页
                url = data.get("@odata.nextLink")

            logger.info(f"✓ 获取 {len(all_files)} 个文件/文件夹")
            return all_files

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取驱动器文件失败: {e}")
            return []

    def download_file(self, file_id: str) -> Optional[bytes]:
        """
        下载文件内容
        Args:
            file_id: 文件ID
        Returns:
            文件内容或None
        """
        try:
            if not self.drive_id:
                self.get_drive_id()

            url = f"{GRAPH_API_ENDPOINT}/drives/{self.drive_id}/items/{file_id}/content"
            headers = self._get_headers()

            response = self.session.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            logger.debug(f"✓ 下载文件 {file_id}")
            return response.content

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 下载文件失败: {e}")
            return None

    def get_page_content(self, page_id: str) -> Optional[Dict]:
        """
        获取SharePoint页面内容
        Args:
            page_id: 页面ID
        Returns:
            页面内容或None
        """
        try:
            if not self.site_id:
                self.get_site_id()

            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/pages/{page_id}"
            headers = self._get_headers()

            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            page_data = response.json()
            logger.info(f"✓ 获取页面 {page_id}")
            return page_data

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取页面失败: {e}")
            return None

    def get_all_pages(self) -> List[Dict]:
        """
        获取所有SharePoint页面
        Returns:
            页面列表
        """
        try:
            if not self.site_id:
                self.get_site_id()

            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/pages"
            headers = self._get_headers()

            all_pages = []
            while url:
                response = self.session.get(url, headers=headers, timeout=10)
                response.raise_for_status()

                data = response.json()
                all_pages.extend(data.get("value", []))

                # 处理分页
                url = data.get("@odata.nextLink")

            logger.info(f"✓ 获取 {len(all_pages)} 个页面")
            return all_pages

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取页面列表失败: {e}")
            return []
