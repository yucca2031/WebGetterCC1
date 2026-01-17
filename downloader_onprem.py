#!/usr/bin/env python3
"""
On-Premises SharePoint Downloader
使用 NTLM 身份验证和 HTML 内容提取
"""

import sys
import os
from pathlib import Path
import logging
from typing import Optional
from bs4 import BeautifulSoup
import requests

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from src.auth_onprem import OnPremSharePointAuthenticator

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OnPremSharePointDownloader:
    """On-Premises SharePoint HTML-based downloader"""

    def __init__(self, auth: OnPremSharePointAuthenticator, site_url: str):
        """
        初始化下载器
        Args:
            auth: OnPremSharePointAuthenticator 认证器
            site_url: SharePoint 站点 URL
        """
        self.auth = auth
        self.site_url = site_url.rstrip('/')
        self.session = auth.get_session()
        self.download_dir = Path("./downloads")
        self.download_dir.mkdir(exist_ok=True)
        
        # 用于追踪已访问的 URL
        self.visited_urls = set()
        self.download_stats = {
            'files_downloaded': 0,
            'files_failed': 0,
            'pages_crawled': 0,
            'pages_failed': 0,
        }

    def get_page_content(self) -> Optional[str]:
        """
        获取 SharePoint 页面的 HTML 内容
        Returns:
            str: HTML 内容，失败返回 None
        """
        try:
            response = self.session.get(self.site_url, timeout=30)
            if response.status_code == 200:
                return response.text
            else:
                logger.error(f"❌ 无法获取页面 (HTTP {response.status_code})")
                return None
        except Exception as e:
            logger.error(f"❌ 获取页面失败: {str(e)}")
            return False

    def extract_links(self, html_content: str, link_types: list = None) -> dict:
        """
        从 HTML 中提取链接
        Args:
            html_content: HTML 内容
            link_types: 要提取的链接类型 ['documents', 'pages', 'images']
        Returns:
            dict: 分类的链接 {type: [links]}
        """
        if link_types is None:
            link_types = ['documents', 'pages', 'images']

        soup = BeautifulSoup(html_content, 'html.parser')
        links = {
            'documents': [],
            'pages': [],
            'images': [],
            'all': []
        }

        # 提取所有链接（包括导航菜单）
        for a in soup.find_all('a', href=True):
            href = a.get('href')
            text = a.get_text(strip=True)

            if not href or not text:
                continue

            # 跳过 JavaScript 和空链接
            if href.startswith('javascript:') or href.startswith('#'):
                continue

            # 分类链接
            href_lower = href.lower()
            
            if any(ext in href_lower for ext in ['.doc', '.docx', '.xlsx', '.xls', '.pdf', '.ppt', '.pptx', '.zip', '.rar', '.7z']):
                links['documents'].append({'url': href, 'text': text})
            elif any(ext in href_lower for ext in ['.htm', '.html', '.aspx', '.php', '.jsp']):
                links['pages'].append({'url': href, 'text': text})
            elif any(ext in href_lower for ext in ['.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp']):
                links['images'].append({'url': href, 'text': text})
            else:
                # 其他所有链接视为页面链接（用于爬取）
                links['pages'].append({'url': href, 'text': text})

            links['all'].append({'url': href, 'text': text})

        return links

    def list_documents(self):
        """列出 SharePoint 中的文档"""
        logger.info("正在获取 SharePoint 内容...")

        html_content = self.get_page_content()
        if not html_content:
            logger.error("❌ 无法获取页面内容")
            return False

        links = self.extract_links(html_content)

        if links['documents']:
            logger.info(f"\n📄 发现 {len(links['documents'])} 个文档:")
            for i, doc in enumerate(links['documents'], 1):
                logger.info(f"   {i}. {doc['text']}")
                logger.info(f"      URL: {doc['url']}")
        else:
            logger.info("⚠️ 未发现文档")

        if links['pages']:
            logger.info(f"\n📄 发现 {len(links['pages'])} 个页面:")
            for i, page in enumerate(links['pages'], 1):
                logger.info(f"   {i}. {page['text']}")
                logger.info(f"      URL: {page['url']}")
        else:
            logger.info("⚠️ 未发现页面")

        logger.info(f"\n🔗 总共发现 {len(links['all'])} 个链接")

        return True

    def is_internal_url(self, url: str) -> bool:
        """检查 URL 是否是内部链接（同一域名）"""
        if not url or url.startswith('javascript:') or url.startswith('#'):
            return False
        
        # 提取域名
        try:
            from urllib.parse import urlparse
            parsed_url = urlparse(url)
            parsed_site = urlparse(self.site_url)
            
            # 相对 URL 视为内部链接
            if not parsed_url.netloc:
                return True
            
            # 同域名视为内部链接
            return parsed_url.netloc == parsed_site.netloc
        except:
            return False

    def normalize_url(self, url: str) -> str:
        """规范化 URL（处理相对 URL，去除 Fragment）"""
        from urllib.parse import urljoin, urlparse, urlunparse
        
        if not url:
            return ""
        
        # 处理相对 URL
        if url.startswith('/'):
            # 绝对路径
            parsed = urlparse(self.site_url)
            url = f"{parsed.scheme}://{parsed.netloc}{url}"
        elif not url.startswith('http'):
            # 相对路径
            url = urljoin(self.site_url, url)
        
        # 去除 Fragment（#后面的内容）
        parsed = urlparse(url)
        url = urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, parsed.query, ''))
        
        return url.rstrip('/')

    def crawl_site(self, max_pages: int = 100, verbose: bool = False):
        """
        递归爬取网站内容
        Args:
            max_pages: 最多爬取的页面数量
            verbose: 是否显示详细日志
        """
        import time
        
        logger.info(f"\n【开始递归爬取】最多爬取 {max_pages} 个页面\n")
        
        to_visit = [self.site_url]
        all_files = []
        
        while to_visit and len(self.visited_urls) < max_pages:
            current_url = to_visit.pop(0)
            
            # 规范化 URL
            current_url = self.normalize_url(current_url)
            
            # 检查是否已访问
            if current_url in self.visited_urls:
                continue
            
            self.visited_urls.add(current_url)
            
            # 检查是否是内部 URL
            if not self.is_internal_url(current_url):
                logger.debug(f"⊘ 跳过外部链接: {current_url}")
                continue
            
            # 尝试获取页面
            try:
                logger.info(f"[{len(self.visited_urls)}/{max_pages}] 正在爬取: {current_url}")
                response = self.session.get(current_url, timeout=15)
                
                if response.status_code == 200:
                    self.download_stats['pages_crawled'] += 1
                    
                    # 解析 HTML
                    html_content = response.text
                    links = self.extract_links(html_content)
                    
                    # 显示找到的链接
                    if verbose or len(links['pages']) > 0 or len(links['documents']) > 0:
                        if links['documents']:
                            logger.info(f"   📄 发现 {len(links['documents'])} 个文档")
                            for doc in links['documents'][:3]:  # 只显示前3个
                                logger.debug(f"      - {doc['text'][:50]}")
                        if links['pages']:
                            logger.info(f"   🔗 发现 {len(links['pages'])} 个页面链接")
                            for page in links['pages'][:3]:  # 只显示前3个
                                logger.debug(f"      - {page['text'][:50]}")
                    
                    # 添加页面链接到待访问列表（优先级：同域名页面）
                    for page in links['pages']:
                        page_url = self.normalize_url(page['url'])
                        if page_url and page_url not in self.visited_urls and self.is_internal_url(page_url):
                            to_visit.insert(0, page_url)  # 插入到队列前面，优先访问
                    
                    # 收集所有文档和资源
                    all_files.extend(links['documents'])
                    all_files.extend(links['images'])
                    
                elif response.status_code == 403:
                    logger.debug(f"   ⊘ 禁止访问 (403)")
                    self.download_stats['pages_failed'] += 1
                elif response.status_code == 404:
                    logger.debug(f"   ⊘ 页面不存在 (404)")
                    self.download_stats['pages_failed'] += 1
                else:
                    logger.debug(f"   ⊘ HTTP {response.status_code}")
                    self.download_stats['pages_failed'] += 1
                    
            except requests.exceptions.Timeout:
                logger.debug(f"   ⊘ 超时")
                self.download_stats['pages_failed'] += 1
            except Exception as e:
                logger.debug(f"   ⊘ 错误: {str(e)[:50]}")
                self.download_stats['pages_failed'] += 1
            
            # 礼貌地延迟请求，避免过快访问
            time.sleep(0.3)
        
        logger.info(f"\n爬取完成: 访问了 {len(self.visited_urls)} 个页面")
        logger.info(f"✓ 成功爬取: {self.download_stats['pages_crawled']}")
        logger.info(f"✗ 失败爬取: {self.download_stats['pages_failed']}")
        logger.info(f"\n发现的文件总数: {len(all_files)}")
        
        if all_files:
            # 按类型统计
            doc_count = sum(1 for f in all_files if any(ext in f['url'].lower() for ext in ['.doc', '.docx', '.xlsx', '.xls', '.pdf', '.ppt', '.pptx']))
            img_count = sum(1 for f in all_files if any(ext in f['url'].lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.svg']))
            logger.info(f"  - 文档: {doc_count}")
            logger.info(f"  - 图片: {img_count}")
        
        return all_files

    def download_all_files(self, files: list):
        """
        下载所有文件
        Args:
            files: 文件列表
        """
        if not files:
            logger.warning("没有要下载的文件")
            return
        
        # 去重
        unique_files = {}
        for file in files:
            url = file['url']
            if url not in unique_files:
                unique_files[url] = file
        
        files = list(unique_files.values())
        logger.info(f"\n【开始下载】总共 {len(files)} 个文件\n")
        
        for i, file in enumerate(files, 1):
            url = file['url']
            text = file['text']
            
            # 生成文件名
            filename = url.split('/')[-1]
            if not filename or '.' not in filename:
                filename = f"file_{i}"
            
            logger.info(f"[{i}/{len(files)}] {text if text else filename}")
            
            if self.download_file(url, filename):
                self.download_stats['files_downloaded'] += 1
            else:
                self.download_stats['files_failed'] += 1
        
        logger.info(f"\n" + "="*50)
        logger.info(f"下载完成!")
        logger.info(f"✓ 成功: {self.download_stats['files_downloaded']}")
        logger.info(f"✗ 失败: {self.download_stats['files_failed']}")
        logger.info(f"保存位置: {self.download_dir.absolute()}")

    def download_file(self, url: str, filename: Optional[str] = None) -> bool:
        """
        下载单个文件
        Args:
            url: 文件 URL
            filename: 保存的文件名（如果不提供，从 URL 提取）
        Returns:
            bool: 是否成功
        """
        try:
            # 处理相对 URL
            if url.startswith('/'):
                url = self.site_url.split('/product-library')[0] + url
            elif not url.startswith('http'):
                url = self.site_url + '/' + url.lstrip('/')

            logger.info(f"下载: {url}")

            response = self.session.get(url, timeout=30, stream=True)
            if response.status_code != 200:
                logger.error(f"   ❌ HTTP {response.status_code}")
                return False

            # 确定文件名
            if not filename:
                filename = url.split('/')[-1]
                if not filename or '.' not in filename:
                    filename = 'download'

            filepath = self.download_dir / filename
            logger.info(f"   保存到: {filepath}")

            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            logger.info(f"   ✓ 成功")
            return True

        except Exception as e:
            logger.error(f"   ❌ 错误: {str(e)}")
            return False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='On-Premises SharePoint 下载器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python downloader_onprem.py                    # 列出当前页面的文档
  python downloader_onprem.py --download-all    # 下载当前页面的所有文件
  python downloader_onprem.py --crawl           # 递归爬取整个网站并下载所有文件
  python downloader_onprem.py --crawl --max-pages 200  # 爬取最多 200 个页面
  python downloader_onprem.py --download documents     # 仅下载文档
        """
    )
    
    parser.add_argument('--download-all', action='store_true',
                       help='下载当前页面的所有文档和页面')
    parser.add_argument('--download', type=str, choices=['documents', 'pages', 'images'],
                       help='下载指定类型的内容（当前页面）')
    parser.add_argument('--crawl', action='store_true',
                       help='递归爬取整个网站并下载所有文件')
    parser.add_argument('--max-pages', type=int, default=100,
                       help='爬取时最多访问的页面数 (默认: 100)')
    
    args = parser.parse_args()
    
    print("\n╔════════════════════════════════════╗")
    print("║  On-Premises SharePoint 下载器     ║")
    print("╚════════════════════════════════════╝\n")

    # 加载配置
    load_dotenv()
    sharepoint_url = os.getenv("SHAREPOINT_SITE_URL", "").strip()

    if not sharepoint_url:
        logger.error("❌ 未配置 SHAREPOINT_SITE_URL")
        return False

    # 创建认证器
    logger.info(f"SharePoint URL: {sharepoint_url}")
    auth = OnPremSharePointAuthenticator()

    # 创建下载器
    downloader = OnPremSharePointDownloader(auth, sharepoint_url)

    # 测试连接
    logger.info("\n【步骤1】测试连接...")
    if not auth.test_connection(sharepoint_url):
        logger.error("❌ 连接失败，请检查 URL 和凭证")
        return False

    # 如果请求递归爬取
    if args.crawl:
        logger.info(f"\n【步骤2】递归爬取网站...")
        files = downloader.crawl_site(max_pages=args.max_pages)
        
        logger.info(f"\n【步骤3】下载收集到的文件...")
        downloader.download_all_files(files)
        
    else:
        logger.info("\n【步骤2】获取当前页面内容...")
        html_content = downloader.get_page_content()
        if not html_content:
            logger.error("❌ 无法获取页面内容")
            return False
        
        links = downloader.extract_links(html_content)

        # 列出文档
        logger.info("\n【步骤3】列出内容...")
        downloader.list_documents()

        # 如果请求下载
        if args.download_all or args.download:
            logger.info("\n【步骤4】开始下载...")
            
            if args.download_all:
                # 下载所有文档和页面
                to_download = links['documents'] + links['pages']
                logger.info(f"准备下载 {len(to_download)} 个文件...")
            else:
                # 下载指定类型
                to_download = links[args.download]
                logger.info(f"准备下载 {len(to_download)} 个 {args.download}...")
            
            success_count = 0
            fail_count = 0
            
            for i, item in enumerate(to_download, 1):
                url = item['url']
                text = item['text']
                
                # 生成文件名
                filename = url.split('/')[-1]
                if not filename or '.' not in filename:
                    filename = f"{text[:30]}.html".replace(' ', '_')
                
                logger.info(f"\n[{i}/{len(to_download)}] {text}")
                
                if downloader.download_file(url, filename):
                    success_count += 1
                else:
                    fail_count += 1
            
            logger.info(f"\n" + "="*50)
            logger.info(f"下载完成!")
            logger.info(f"✓ 成功: {success_count}")
            logger.info(f"✗ 失败: {fail_count}")
            logger.info(f"保存位置: {downloader.download_dir.absolute()}")
    
    logger.info("\n✅ 完成")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
