"""
个人用户认证 - 快速启动脚本
无需Azure Portal，只使用您的工作账户登录
"""

import subprocess
import sys
from pathlib import Path

def main():
    print("\n" + "="*60)
    print("SharePoint 下载器 - 个人用户认证快速启动".center(60))
    print("="*60)
    
    # 检查依赖
    print("\n📦 检查依赖...")
    try:
        import requests
        import dotenv
        from msal import PublicClientApplication
        print("✓ 所有必需的库已安装")
    except ImportError:
        print("⚠️ 缺少必需的库，正在安装...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # 检查.env文件
    print("\n⚙️ 检查配置...")
    env_file = Path(".env")
    
    if not env_file.exists():
        print("❌ .env 文件不存在")
        print("📝 创建 .env 文件...")
        subprocess.check_call(["copy", ".env.example", ".env"])
        print("✓ 已创建 .env 文件")
        print("\n请编辑 .env 文件，填入:")
        print("  AZURE_TENANT_ID=your-tenant-id")
        print("  AZURE_CLIENT_ID=your-client-id")
        print("  SHAREPOINT_SITE_URL=您的SharePoint URL")
        print("\n然后重新运行此脚本")
        return 1
    
    # 检查配置
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    tenant_id = os.getenv("AZURE_TENANT_ID")
    client_id = os.getenv("AZURE_CLIENT_ID")
    site_url = os.getenv("SHAREPOINT_SITE_URL")
    
    if not all([tenant_id, client_id]):
        print("❌ .env 文件中缺少必需的配置")
        print("请确保以下字段已填入:")
        print(f"  AZURE_TENANT_ID: {'✓' if tenant_id else '❌'}")
        print(f"  AZURE_CLIENT_ID: {'✓' if client_id else '❌'}")
        return 1
    
    if not site_url:
        print("⚠️ SHAREPOINT_SITE_URL 未设置")
        print("请编辑 .env 文件并添加您的 SharePoint 站点 URL")
        return 1
    
    print(f"✓ 配置检查通过")
    print(f"  Tenant ID: {tenant_id[:8]}...")
    print(f"  Client ID: {client_id[:8]}...")
    print(f"  SharePoint URL: {site_url}")
    
    # 验证配置
    print("\n🔐 验证配置...")
    result = subprocess.run([sys.executable, "verify_setup.py"])
    
    if result.returncode != 0:
        print("❌ 配置验证失败")
        print("请检查 .env 文件中的设置")
        return 1
    
    # 询问用户想要做什么
    print("\n" + "="*60)
    print("配置成功！现在您可以:")
    print("="*60)
    print("\n选项:")
    print("  1. 列出 SharePoint 页面")
    print("     python main.py --interactive --list-pages")
    print("\n  2. 列出所有文件")
    print("     python main.py --interactive --list-files")
    print("\n  3. 下载所有内容")
    print("     python main.py --interactive --download-all")
    print("\n  4. 仅下载文档")
    print("     python main.py --interactive --download-documents")
    print("\n  5. 仅下载页面")
    print("     python main.py --interactive --download-pages")
    print("\n  6. 清除登录信息（用不同账户登录）")
    print("     python main.py --logout")
    
    print("\n选择要运行的操作 (1-6)，或按 Ctrl+C 退出:")
    
    try:
        choice = input("您的选择: ").strip()
        
        commands = {
            "1": ["python", "main.py", "--interactive", "--list-pages"],
            "2": ["python", "main.py", "--interactive", "--list-files"],
            "3": ["python", "main.py", "--interactive", "--download-all"],
            "4": ["python", "main.py", "--interactive", "--download-documents"],
            "5": ["python", "main.py", "--interactive", "--download-pages"],
            "6": ["python", "main.py", "--logout"],
        }
        
        if choice in commands:
            print(f"\n运行: {' '.join(commands[choice])}\n")
            return subprocess.call(commands[choice])
        else:
            print("❌ 无效的选择")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n👋 已退出")
        return 0

if __name__ == "__main__":
    sys.exit(main())
