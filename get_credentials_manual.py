#!/usr/bin/env python3
"""
Manual credential configuration helper for SharePoint Downloader
No Azure CLI required - works with user input
"""

import os
from pathlib import Path


def print_header(text):
    print(f"\n╔{'═' * 40}╗")
    print(f"║ {text:<38} ║")
    print(f"╚{'═' * 40}╝\n")


def print_step(step_num, text):
    print(f"【步骤 {step_num}】{text}")


def get_tenant_id():
    """Guide user to get Tenant ID"""
    print_step(1, "获取 Tenant ID")
    print("""
请从以下位置之一获取您的 Tenant ID：

方式 A - Azure Portal:
  1. 访问 https://portal.azure.com
  2. 点击右上角您的账户头像
  3. 选择 "View" 或查看属性
  4. 找到 "Tenant ID" 或 "Directory ID"

方式 B - Microsoft Entra Portal:
  1. 访问 https://entra.microsoft.com
  2. 左侧菜单 → Identity
  3. Overview → Tenant information
  4. 复制 "Tenant ID"

方式 C - 问 IT 部门:
  告诉他们: "我需要我们组织的 Azure AD Tenant ID"
""")
    
    tenant_id = input("\n请输入或粘贴您的 Tenant ID: ").strip()
    
    if not tenant_id or tenant_id == "your-tenant-id":
        print("❌ 请输入有效的 Tenant ID")
        return get_tenant_id()
    
    if len(tenant_id) < 30:  # UUIDs are typically 36 chars
        confirm = input(f"输入的值看起来很短: '{tenant_id}'. 确认继续? (y/n): ").lower()
        if confirm != 'y':
            return get_tenant_id()
    
    print(f"✓ Tenant ID: {tenant_id}")
    return tenant_id


def get_client_id():
    """Guide user to get Client ID"""
    print_step(2, "获取 Client ID (Application ID)")
    print("""
请从 Azure Portal 获取您的 Client ID：

方式 A - 如果您已有应用注册:
  1. 访问 https://portal.azure.com
  2. 搜索 "App registrations"
  3. 找到您创建的应用 (例如 "SharePoint Downloader")
  4. 复制 "Application (client) ID"

方式 B - 如果您需要创建新应用:
  1. 访问 https://portal.azure.com
  2. 搜索 "App registrations"
  3. 点击 "New registration"
  4. 名字: "SharePoint Downloader"
  5. 重定向 URI: http://localhost:8400
  6. 点击 "Register"
  7. 在 Overview 页面复制 "Application (client) ID"

方式 C - 问 IT 部门:
  告诉他们: "我需要 SharePoint Downloader 应用的 Client ID"
""")
    
    client_id = input("\n请输入或粘贴您的 Client ID: ").strip()
    
    if not client_id or client_id == "your-client-id":
        print("❌ 请输入有效的 Client ID")
        return get_client_id()
    
    if len(client_id) < 30:  # UUIDs are typically 36 chars
        confirm = input(f"输入的值看起来很短: '{client_id}'. 确认继续? (y/n): ").lower()
        if confirm != 'y':
            return get_client_id()
    
    print(f"✓ Client ID: {client_id}")
    return client_id


def update_env_file(tenant_id, client_id):
    """Update .env file with credentials"""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("❌ .env 文件不存在")
        return False
    
    # Read current content
    content = env_file.read_text()
    
    # Replace placeholders
    content = content.replace("AZURE_TENANT_ID=your-tenant-id", f"AZURE_TENANT_ID={tenant_id}")
    content = content.replace("AZURE_CLIENT_ID=your-client-id", f"AZURE_CLIENT_ID={client_id}")
    
    # Write back
    env_file.write_text(content)
    print(f"\n✓ .env 文件已更新")
    return True


def verify_setup():
    """Verify the configuration"""
    from dotenv import load_dotenv
    
    print_step(3, "验证配置")
    
    load_dotenv()
    
    tenant_id = os.getenv("AZURE_TENANT_ID", "").strip()
    client_id = os.getenv("AZURE_CLIENT_ID", "").strip()
    sharepoint_url = os.getenv("SHAREPOINT_SITE_URL", "").strip()
    
    checks = [
        ("Tenant ID", tenant_id, tenant_id and tenant_id != "your-tenant-id"),
        ("Client ID", client_id, client_id and client_id != "your-client-id"),
        ("SharePoint URL", sharepoint_url, bool(sharepoint_url)),
    ]
    
    all_passed = True
    for name, value, passed in checks:
        status = "✓" if passed else "❌"
        print(f"{status} {name}: {value if value else '[未设置]'}")
        if not passed:
            all_passed = False
    
    return all_passed


def main():
    print_header("SharePoint 下载器 - 手动凭证配置")
    
    print("此脚本将帮助您配置 Azure 凭证，无需安装 Azure CLI\n")
    
    # Get credentials from user
    tenant_id = get_tenant_id()
    client_id = get_client_id()
    
    # Update .env
    print_step(3, "更新 .env 文件")
    if update_env_file(tenant_id, client_id):
        print("\n下一步:")
        print("1. 运行验证脚本:     python verify_setup.py")
        print("2. 测试应用:         python main.py --interactive --list-pages")
        print("3. 完整下载:         python main.py --interactive --download-all")
    else:
        print("❌ 更新失败")


if __name__ == "__main__":
    main()
