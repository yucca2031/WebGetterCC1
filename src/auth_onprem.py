"""
On-Premises SharePoint 认证模块
支持 NTLM (Windows 身份验证)
"""

import requests
import logging
from typing import Optional
from requests_ntlm import HttpNtlmAuth
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class OnPremSharePointAuthenticator:
    """On-Premises SharePoint NTLM 认证器"""

    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        """
        初始化 NTLM 认证器
        Args:
            username: Windows 用户名 (格式: domain\\username 或 username)
            password: Windows 密码 (如果不提供，使用当前用户凭证)
        """
        self.username = username
        self.password = password
        self.access_token = None
        self.token_type = "NTLM"
        
    def get_auth_headers(self) -> dict:
        """获取用于请求的认证头"""
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
    
    def get_session(self) -> requests.Session:
        """
        获取带有 NTLM 认证的请求会话
        Returns:
            requests.Session: 配置了 NTLM 认证的会话
        """
        session = requests.Session()
        
        if self.username and self.password:
            # 使用提供的凭证
            session.auth = HttpNtlmAuth(self.username, self.password)
            logger.info(f"✓ 使用提供的凭证: {self.username}")
        else:
            # 使用当前 Windows 用户凭证
            session.auth = HttpNtlmAuth(username=None, password=None)
            logger.info("✓ 使用当前 Windows 用户凭证 (NTLM)")
        
        # 配置重试
        session.verify = True  # 验证 SSL (如需跳过，设为 False)
        
        return session
    
    def test_connection(self, sharepoint_url: str) -> bool:
        """
        测试与 SharePoint 的连接
        Args:
            sharepoint_url: SharePoint 站点 URL
        Returns:
            bool: 连接是否成功
        """
        try:
            session = self.get_session()
            
            # 尝试多个可能的 REST API 端点
            base_url = sharepoint_url.rstrip('/')
            
            # 可能的 URL:
            urls_to_try = [
                (f"{base_url}/_api/web", "Web REST API"),
                (f"{base_url}/_api/web/lists", "Lists REST API"),
                (f"{base_url}/_vti_bin/client.svc", "Client.svc"),
                (f"{base_url}/_api/site", "Site REST API"),
                (base_url, "Base URL (HTML)"),
            ]
            
            for test_url, description in urls_to_try:
                try:
                    logger.info(f"尝试: {description}")
                    logger.info(f"  URL: {test_url}")
                    response = session.get(test_url, timeout=10)
                    
                    logger.info(f"  响应码: {response.status_code}")
                    
                    if response.status_code in [200, 201]:
                        logger.info(f"✓ 成功连接到 SharePoint")
                        logger.info(f"  URL: {sharepoint_url}")
                        logger.info(f"  端点: {test_url}")
                        if "html" in response.headers.get("content-type", "").lower():
                            logger.info(f"  响应类型: HTML (页面内容)")
                        else:
                            logger.info(f"  响应类型: {response.headers.get('content-type', 'unknown')}")
                        return True
                    elif response.status_code == 401:
                        logger.error(f"❌ 认证失败 (HTTP 401)")
                        logger.error(f"   检查用户名和密码")
                        logger.debug(f"   响应: {response.text[:200]}")
                        return False
                    elif response.status_code == 403:
                        logger.warning(f"⚠️ 禁止访问 (HTTP 403) - {description}")
                        logger.warning(f"   可能权限不足")
                        continue
                    elif response.status_code == 404:
                        logger.debug(f"   端点不存在 (404): {description}")
                        continue
                    else:
                        logger.debug(f"   HTTP {response.status_code}: {description}")
                        # 即使非 200，如果能连接也说明服务器在响应
                        if response.status_code < 500:
                            logger.info(f"✓ 服务器正在响应 (HTTP {response.status_code})")
                            logger.info(f"  这表明网络连接良好")
                            return True
                        
                except requests.exceptions.Timeout:
                    logger.debug(f"   超时: {description}")
                    continue
                except requests.exceptions.RequestException as e:
                    logger.debug(f"   请求失败: {str(e)[:100]}")
                    continue
            
            logger.error(f"❌ 无法连接到有效的 SharePoint 端点")
            logger.error(f"   基础 URL: {sharepoint_url}")
            logger.error(f"\n   可能的原因:")
            logger.error(f"   1. SharePoint 服务未运行或无法访问")
            logger.error(f"   2. 网络连接问题")
            logger.error(f"   3. 防火墙阻止")
            logger.error(f"   4. URL 不正确")
            logger.error(f"\n   请在浏览器中验证 URL 是否可访问")
            return False
                
        except requests.exceptions.ConnectionError as e:
            logger.error(f"❌ 无法连接到 SharePoint")
            logger.error(f"   URL: {sharepoint_url}")
            logger.error(f"   错误: {str(e)}")
            logger.error(f"\n   请检查:")
            logger.error(f"   1. URL 是否正确")
            logger.error(f"   2. 网络连接是否正常")
            logger.error(f"   3. DNS 是否能解析该域名")
            return False
        except Exception as e:
            logger.error(f"❌ 连接测试失败: {str(e)}")
            return False
