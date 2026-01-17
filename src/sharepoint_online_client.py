"""
SharePoint Online 客户端
直接使用访问令牌与 Microsoft Graph API 交互
支持递归爬取和文件下载
"""

import requests
import logging
import time
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

GRAPH_API_ENDPOINT = "https://graph.microsoft.com/v1.0"
RETRY_DELAY = 0.3  # 请求间隔，避免触发限流


class SharePointOnlineClient:
    """SharePoint Online 客户端 - 使用 Graph API"""

    def __init__(self, site_url: str, access_token: str):
        """
        初始化客户端
        Args:
            site_url: SharePoint 站点 URL (如 https://globalscc.sharepoint.com/sites/scc1)
            access_token: Azure AD 访问令牌
        """
        self.site_url = site_url.rstrip('/')
        self.access_token = access_token
        self.session = self._create_session()
        self.site_id = None
        self.drive_id = None
        self.base_domain = urlparse(site_url).netloc
        
        logger.info(f"✓ 已初始化 SharePoint Online 客户端")
        logger.info(f"  URL: {self.site_url}")

    def _create_session(self) -> requests.Session:
        """创建带重试机制的会话"""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=3,
            backoff_factor=0.3,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        
        return session

    def _get_headers(self) -> dict:
        """获取认证请求头"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

    def get_site_id(self) -> Optional[str]:
        """
        获取 SharePoint 站点 ID
        Returns:
            站点 ID 或 None
        """
        if self.site_id:
            return self.site_id
        
        try:
            # 从 URL 解析站点路径
            # 例如: https://globalscc.sharepoint.com/sites/scc1
            # 提取: globalscc.sharepoint.com 和 /sites/scc1
            parsed = urlparse(self.site_url)
            hostname = parsed.netloc
            site_path = parsed.path
            
            # 调用 Graph API 获取站点 ID
            url = f"{GRAPH_API_ENDPOINT}/sites/{hostname}:{site_path}"
            headers = self._get_headers()
            
            logger.info(f"正在获取站点 ID...")
            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            site_data = response.json()
            self.site_id = site_data.get("id")
            
            logger.info(f"✓ 站点 ID: {self.site_id}")
            return self.site_id
            
        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取站点 ID 失败: {e}")
            # 返回基本的 site_id (作为备选)
            return None

    def get_drive_id(self) -> Optional[str]:
        """
        获取默认 Drive (文档库) ID
        Returns:
            Drive ID 或 None
        """
        if self.drive_id:
            return self.drive_id
        
        try:
            if not self.site_id:
                self.get_site_id()
            
            if not self.site_id:
                logger.warning("⚠️  无法获取站点 ID，尝试使用默认 Drive")
                return None
            
            url = f"{GRAPH_API_ENDPOINT}/sites/{self.site_id}/drives?$top=1"
            headers = self._get_headers()
            
            logger.info(f"正在获取 Drive ID...")
            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            drives = response.json().get("value", [])
            if drives:
                self.drive_id = drives[0]["id"]
                logger.info(f"✓ Drive ID: {self.drive_id}")
                return self.drive_id
            else:
                logger.warning("⚠️  未找到 Drive")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取 Drive ID 失败: {e}")
            return None

    def get_page_content(self, url: str) -> Optional[str]:
        """
        获取页面 HTML 内容
        Args:
            url: 页面 URL
        Returns:
            HTML 内容 或 None
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "User-Agent": "Mozilla/5.0"
            }
            
            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            return response.text
            
        except requests.exceptions.RequestException as e:
            logger.debug(f"获取页面内容失败 {url}: {e}")
            return None

    def extract_links(self, html_content: str) -> Dict[str, List]:
        """
        从 HTML 中提取链接
        Args:
            html_content: HTML 内容
        Returns:
            包含 documents 和 pages 的字典
        """
        links = {
            'documents': [],
            'pages': [],
            'images': []
        }
        
        if not html_content:
            return links
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link.get('href', '').strip()
                text = link.get_text(strip=True)
                
                if not href or href.startswith('#'):
                    continue
                
                # 检查是否为文件
                doc_extensions = {
                    '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
                    '.zip', '.rar', '.7z', '.txt', '.csv', '.json', '.xml'
                }
                
                img_extensions = {
                    '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg'
                }
                
                href_lower = href.lower()
                
                # 获取文件扩展名
                file_ext = None
                for ext in doc_extensions | img_extensions:
                    if ext in href_lower:
                        file_ext = ext
                        break
                
                if file_ext in doc_extensions:
                    links['documents'].append({
                        'url': href,
                        'text': text or 'Document'
                    })
                elif file_ext in img_extensions:
                    links['images'].append({
                        'url': href,
                        'text': text or 'Image'
                    })
                else:
                    # 视为页面链接
                    if text:
                        links['pages'].append({
                            'url': href,
                            'text': text
                        })
            
            return links
            
        except Exception as e:
            logger.error(f"提取链接失败: {e}")
            return links

    def is_internal_url(self, url: str) -> bool:
        """
        检查 URL 是否为内部 SharePoint 链接
        Args:
            url: URL
        Returns:
            是否为内部链接
        """
        if not url or url.startswith('#'):
            return False
        
        # 相对 URL 视为内部
        if not url.startswith('http'):
            return True
        
        # 检查是否为同一域名
        parsed = urlparse(url)
        return self.base_domain in parsed.netloc or 's3' in parsed.netloc

    def normalize_url(self, url: str, base_url: str = None) -> Optional[str]:
        """
        规范化 URL
        Args:
            url: 要规范化的 URL
            base_url: 基础 URL
        Returns:
            规范化后的 URL 或 None
        """
        if not url:
            return None
        
        # 移除 fragment
        if '#' in url:
            url = url.split('#')[0]
        
        # 处理相对 URL
        if not url.startswith('http'):
            base = base_url or self.site_url
            url = urljoin(base, url)
        
        return url

    def crawl_site(self, max_pages: int = 100, verbose: bool = False) -> Dict:
        """
        递归爬取网站
        Args:
            max_pages: 最大页面数
            verbose: 是否显示详细日志
        Returns:
            包含统计信息和发现链接的字典
        """
        visited = set()
        to_visit = [self.site_url]
        all_documents = []
        all_pages = []
        failed_pages = []
        
        logger.info(f"开始爬取网站 (最多 {max_pages} 页)...")
        
        while to_visit and len(visited) < max_pages:
            page_url = to_visit.pop(0)
            
            # 规范化 URL
            page_url = self.normalize_url(page_url)
            if not page_url:
                continue
            
            if page_url in visited:
                continue
            
            visited.add(page_url)
            current_page_num = len(visited)
            
            logger.info(f"[{current_page_num}/{max_pages}] 正在访问: {page_url[:80]}...")
            
            try:
                # 获取页面内容
                time.sleep(RETRY_DELAY)
                content = self.get_page_content(page_url)
                
                if not content:
                    logger.warning(f"  ⚠️  无法获取内容")
                    failed_pages.append(page_url)
                    continue
                
                # 提取链接
                links = self.extract_links(content)
                
                # 记录发现的文档
                for doc in links.get('documents', []):
                    doc_url = self.normalize_url(doc['url'], page_url)
                    if doc_url and doc_url not in [d['url'] for d in all_documents]:
                        all_documents.append({'url': doc_url, 'text': doc['text']})
                
                if verbose and links['documents']:
                    logger.info(f"    📄 发现 {len(links['documents'])} 个文档")
                
                # 发现的页面链接加入队列
                for page in links.get('pages', []):
                    page_url_new = self.normalize_url(page['url'], page_url)
                    if page_url_new and self.is_internal_url(page_url_new) and page_url_new not in visited:
                        to_visit.insert(0, page_url_new)  # 优先级队列
                
                if verbose and links['pages']:
                    logger.info(f"    🔗 发现 {len(links['pages'])} 个页面链接")
                
                logger.info(f"  ✓ 成功")
                
            except Exception as e:
                logger.error(f"  ✗ 错误: {e}")
                failed_pages.append(page_url)
        
        logger.info(f"\n爬取完成!")
        logger.info(f"  ✓ 已访问: {len(visited)} 页")
        logger.info(f"  ✗ 失败: {len(failed_pages)} 页")
        logger.info(f"  📄 发现文档: {len(all_documents)} 个")
        
        return {
            'pages_crawled': len(visited),
            'pages_failed': len(failed_pages),
            'total_files': len(all_documents),
            'documents': all_documents,
            'pages': all_pages,
            'failed_pages': failed_pages
        }

    def download_file(self, url: str, filename: str, save_path: str) -> bool:
        """
        下载单个文件
        Args:
            url: 文件 URL
            filename: 文件名
            save_path: 保存路径
        Returns:
            是否成功
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "User-Agent": "Mozilla/5.0"
            }
            
            response = self.session.get(url, headers=headers, timeout=30, stream=True)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"  ✓ 下载成功: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"  ✗ 下载失败: {e}")
            return False
