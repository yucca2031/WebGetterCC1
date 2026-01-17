#!/usr/bin/env python3
"""
On-Premises SharePoint 连接测试
使用 NTLM 身份验证 (Windows 凭证)
"""

import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from src.auth_onprem import OnPremSharePointAuthenticator
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    print("\n╔════════════════════════════════════╗")
    print("║  On-Premises SharePoint 连接测试   ║")
    print("╚════════════════════════════════════╝\n")
    
    # 加载配置
    load_dotenv()
    sharepoint_url = os.getenv("SHAREPOINT_SITE_URL", "").strip()
    
    if not sharepoint_url:
        print("❌ 未找到 SHAREPOINT_SITE_URL 配置")
        print("   请在 .env 文件中设置: SHAREPOINT_SITE_URL=http://your-sharepoint-url")
        return False
    
    print(f"SharePoint URL: {sharepoint_url}\n")
    
    # 方式 1: 使用当前 Windows 用户
    print("【方式 1】使用当前 Windows 用户凭证")
    print("=" * 40)
    
    auth = OnPremSharePointAuthenticator()
    
    if auth.test_connection(sharepoint_url):
        print("\n✅ 连接成功！\n")
        print("您可以运行:")
        print("  python main.py --onprem")
        return True
    else:
        print("\n❌ 当前 Windows 用户连接失败\n")
    
    # 方式 2: 提供明确的用户名和密码
    print("\n【方式 2】使用自定义 Windows 用户")
    print("=" * 40)
    print("如果需要使用不同的用户账户:\n")
    
    username = input("请输入用户名 (格式: DOMAIN\\username 或 username): ").strip()
    if not username:
        print("跳过自定义用户登录")
        return False
    
    password = input("请输入密码: ").strip()
    if not password:
        print("密码不能为空")
        return False
    
    auth2 = OnPremSharePointAuthenticator(username=username, password=password)
    
    if auth2.test_connection(sharepoint_url):
        print("\n✅ 连接成功！\n")
        print("您现在可以使用这个用户运行应用:")
        print(f"  python main.py --onprem --username \"{username}\"")
        
        # 提示保存凭证
        save_choice = input("\n是否将用户名保存到 .env 文件? (y/n): ").lower()
        if save_choice == 'y':
            with open('.env', 'a') as f:
                f.write(f"\n# On-Premises SharePoint 认证\n")
                f.write(f"SHAREPOINT_USERNAME={username}\n")
                print("✓ 用户名已保存到 .env")
                print("  注意: 密码未保存，下次运行时需要输入")
        
        return True
    else:
        print("\n❌ 自定义用户连接失败")
        print("   请检查用户名、密码和 SharePoint URL")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
