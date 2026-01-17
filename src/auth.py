"""
Azure AD 认证模块
支持两种模式:
1. 客户端凭证流 (应用级别) - 使用 Client ID + Client Secret
2. 用户交互流 (个人级别) - 使用 Client ID + 用户登录
"""

import requests
import logging
import os
from typing import Optional
from config.config import (
    AZURE_AD_ENDPOINT,
    TENANT_ID,
    CLIENT_ID,
    CLIENT_SECRET,
    GRAPH_API_ENDPOINT
)

logger = logging.getLogger(__name__)

# 尝试导入 MSAL (用户交互认证)
try:
    from msal import PublicClientApplication
    MSAL_AVAILABLE = True
except ImportError:
    MSAL_AVAILABLE = False
    logger.warning("⚠️ MSAL 库未安装，使用客户端凭证流。运行: pip install msal")


class SharePointAuthenticator:
    """SharePoint 认证器 - 支持客户端凭证和用户交互两种模式"""

    def __init__(self, use_interactive: bool = False):
        """
        初始化认证器
        Args:
            use_interactive: 是否使用用户交互流 (个人认证)
                           False 使用应用级别认证
        """
        self.tenant_id = TENANT_ID
        self.client_id = CLIENT_ID
        self.client_secret = CLIENT_SECRET
        self.access_token = None
        self.token_type = "Bearer"
        self.use_interactive = use_interactive
        
        # 如果使用交互式认证，检查MSAL是否可用
        if self.use_interactive and not MSAL_AVAILABLE:
            logger.error("❌ MSAL 库未安装，无法使用交互式认证")
            logger.info("运行: pip install msal")
            raise ImportError("MSAL is required for interactive authentication")
        
        # 初始化 MSAL 应用 (如果使用交互式)
        if self.use_interactive:
            self.msal_app = PublicClientApplication(
                CLIENT_ID,
                authority=f"https://login.microsoftonline.com/{TENANT_ID}"
            )
            logger.info("✓ 已初始化交互式认证 (个人级别)")
        else:
            logger.info("✓ 已初始化应用级别认证")

    def get_access_token(self) -> Optional[str]:
        """
        获取访问令牌
        如果使用交互式认证，会在浏览器中打开登录窗口
        
        Returns:
            访问令牌 (str) 或 None 如果失败
        """
        if self.use_interactive:
            return self._get_token_interactive()
        else:
            return self._get_token_client_credentials()

    def _get_token_client_credentials(self) -> Optional[str]:
        """
        使用客户端凭证流获取令牌 (应用级别)
        Returns:
            访问令牌 或 None
        """
        try:
            token_url = f"{AZURE_AD_ENDPOINT}/{self.tenant_id}/oauth2/v2.0/token"

            payload = {
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": f"{GRAPH_API_ENDPOINT}/.default"
            }

            response = requests.post(token_url, data=payload, timeout=10)
            response.raise_for_status()

            token_data = response.json()
            self.access_token = token_data.get("access_token")

            logger.info("✓ 使用应用凭证成功获取访问令牌")
            return self.access_token

        except requests.exceptions.RequestException as e:
            logger.error(f"✗ 获取访问令牌失败: {e}")
            return None

    def _get_token_interactive(self) -> Optional[str]:
        """
        使用交互式流获取令牌 (个人级别)
        会在浏览器中打开登录窗口
        
        Returns:
            访问令牌 或 None
        """
        try:
            # 首先尝试从缓存获取
            accounts = self.msal_app.get_accounts()
            
            if accounts:
                logger.info("ℹ️ 从缓存中找到现有账户，使用缓存的令牌...")
                account = accounts[0]
                token_result = self.msal_app.acquire_token_silent(
                    scopes=["https://graph.microsoft.com/.default"],
                    account=account
                )
                
                if "access_token" in token_result:
                    self.access_token = token_result["access_token"]
                    logger.info("✓ 从缓存中成功获取访问令牌")
                    return self.access_token
            
            # 如果缓存无效，进行交互式登录
            logger.info("🌐 在浏览器中打开登录窗口...")
            logger.info("请在浏览器中使用您的工作账户登录")
            
            token_result = self.msal_app.acquire_token_interactive(
                scopes=["https://graph.microsoft.com/.default"],
                prompt="select_account"
            )
            
            if "access_token" in token_result:
                self.access_token = token_result["access_token"]
                logger.info("✓ 用户认证成功，已获取访问令牌")
                logger.info(f"📧 已登录账户: {token_result.get('id_token_claims', {}).get('preferred_username', '未知')}")
                return self.access_token
            else:
                error_msg = token_result.get("error_description", token_result.get("error", "未知错误"))
                logger.error(f"✗ 用户认证失败: {error_msg}")
                return None
                
        except Exception as e:
            logger.error(f"✗ 交互式认证出错: {e}")
            return None

    def get_auth_headers(self) -> dict:
        """
        获取包含认证令牌的请求头
        Returns:
            请求头字典
        """
        if not self.access_token:
            self.get_access_token()

        return {
            "Authorization": f"{self.token_type} {self.access_token}",
            "Content-Type": "application/json"
        }

    def refresh_token_if_needed(self):
        """如果需要刷新令牌"""
        if not self.access_token:
            self.get_access_token()

    def clear_cache(self):
        """
        清除交互式认证缓存
        用户下次运行时需要重新登录
        """
        if self.use_interactive:
            try:
                accounts = self.msal_app.get_accounts()
                for account in accounts:
                    self.msal_app.remove_account(account)
                logger.info("✓ 已清除认证缓存")
            except Exception as e:
                logger.error(f"✗ 清除缓存失败: {e}")
