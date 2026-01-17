"""
SharePoint 下载器配置文件
"""

import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# Azure AD 认证配置
AZURE_AD_ENDPOINT = "https://login.microsoftonline.com"
TENANT_ID = os.getenv("AZURE_TENANT_ID", "your-tenant-id")
CLIENT_ID = os.getenv("AZURE_CLIENT_ID", "your-client-id")
CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET", "your-client-secret")

# Microsoft Graph API 配置
GRAPH_API_ENDPOINT = "https://graph.microsoft.com/v1.0"
SHAREPOINT_ENDPOINT = "https://graph.microsoft.com/v1.0/sites"

# SharePoint 站点配置
SHAREPOINT_SITE_URL = os.getenv("SHAREPOINT_SITE_URL", "https://company.sharepoint.com/sites/yoursite")

# 下载配置
DOWNLOAD_PATH = os.getenv("DOWNLOAD_PATH", "./downloads")
MAX_WORKERS = int(os.getenv("MAX_WORKERS", "5"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1024 * 1024"))  # 1MB

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "./logs/sharepoint_downloader.log")

# API 重试配置
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY = int(os.getenv("RETRY_DELAY", "2"))

# 代理配置（可选）
PROXY = os.getenv("PROXY", None)

# 下载项目类型
ITEM_TYPES = {
    "document": "documents",
    "attachment": "attachments",
    "page": "pages"
}
