"""
Azure CLI 自动化配置脚本
无需访问Azure Portal，直接使用命令行配置应用
"""

import subprocess
import json
import sys
import os
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}✓{Colors.RESET} {msg}")

def print_error(msg):
    print(f"{Colors.RED}✗{Colors.RESET} {msg}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠{Colors.RESET} {msg}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ{Colors.RESET} {msg}")

def run_command(cmd, description=""):
    """运行命令并返回输出"""
    if description:
        print_info(f"执行: {description}")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            return result.stdout.strip(), None
        else:
            return None, result.stderr.strip()
    except Exception as e:
        return None, str(e)

def check_azure_cli():
    """检查Azure CLI是否安装"""
    print(f"\n{Colors.BLUE}=== 检查Azure CLI ==={Colors.RESET}")
    
    output, error = run_command("az version", "检查Azure CLI版本")
    if output:
        print_success("Azure CLI已安装")
        return True
    else:
        print_error("Azure CLI未安装或无法访问")
        print_info("请安装Azure CLI:")
        print("  Windows: https://aka.ms/installazurecliwindows")
        print("  或运行: pip install azure-cli")
        return False

def login_azure():
    """登录到Azure"""
    print(f"\n{Colors.BLUE}=== 登录Azure ==={Colors.RESET}")
    
    print_info("将在浏览器中打开登录页面...")
    output, error = run_command("az login", "登录到Azure")
    
    if output:
        try:
            result = json.loads(output)
            if isinstance(result, list) and len(result) > 0:
                print_success("成功登录到Azure")
                return result[0]['tenantId']
        except:
            pass
    
    print_error("登录失败")
    print_info("请确保:")
    print("  1. 您可以访问 https://login.microsoftonline.com")
    print("  2. 您有有效的Microsoft账户")
    return None

def create_app(app_name="SharePoint-Downloader", tenant_id=None):
    """创建应用注册"""
    print(f"\n{Colors.BLUE}=== 创建应用注册 ==={Colors.RESET}")
    
    # 创建应用
    cmd = f'az ad app create --display-name "{app_name}"'
    output, error = run_command(cmd, f"创建应用: {app_name}")
    
    if not output:
        print_error(f"创建应用失败: {error}")
        return None
    
    try:
        app_data = json.loads(output)
        client_id = app_data.get('appId')
        print_success(f"应用已创建")
        print_info(f"Client ID (应用ID): {client_id}")
        return client_id
    except Exception as e:
        print_error(f"解析应用数据失败: {e}")
        return None

def create_client_secret(client_id):
    """创建客户端密钥"""
    print(f"\n{Colors.BLUE}=== 创建客户端密钥 ==={Colors.RESET}")
    
    cmd = f'az ad app credential reset --id {client_id} --display-name "downloader-secret" --output json'
    output, error = run_command(cmd, "创建客户端密钥")
    
    if not output:
        print_error(f"创建密钥失败: {error}")
        return None
    
    try:
        data = json.loads(output)
        secret = data.get('password')
        if secret:
            print_success("客户端密钥已创建")
            print_warning("⚠️ 保存此密钥，稍后将无法再次获取!")
            print_info(f"Client Secret: {secret}")
            return secret
    except Exception as e:
        print_error(f"解析密钥数据失败: {e}")
    
    return None

def get_tenant_id():
    """获取租户ID"""
    print(f"\n{Colors.BLUE}=== 获取租户ID ==={Colors.RESET}")
    
    cmd = "az account show --output json"
    output, error = run_command(cmd, "获取账户信息")
    
    if output:
        try:
            data = json.loads(output)
            tenant_id = data.get('tenantId')
            print_success(f"租户ID: {tenant_id}")
            return tenant_id
        except:
            pass
    
    print_error("获取租户ID失败")
    return None

def add_api_permissions(client_id):
    """添加API权限"""
    print(f"\n{Colors.BLUE}=== 添加API权限 ==={Colors.RESET}")
    
    # Microsoft Graph API ID
    graph_api = "00000003-0000-0000-c000-000000000000"
    
    # 权限ID
    permissions = {
        "Sites.Read.All": "9a5d68fd-e5b5-4257-a627-c25ef8910ed8",
        "Files.Read.All": "e1fe6dd8-ba31-4d61-89e7-88639da4683d",
        "List.Read.All": "37f7f235-527c-4136-accd-4a02d197296e"
    }
    
    for perm_name, perm_id in permissions.items():
        cmd = f'az ad app permission add --id {client_id} --api {graph_api} --api-permissions {perm_id}=Role'
        output, error = run_command(cmd, f"添加权限: {perm_name}")
        
        if error and "already exists" not in error:
            print_warning(f"添加权限失败: {perm_name} ({error})")
        else:
            print_success(f"权限已添加: {perm_name}")
    
    # 授予管理员同意
    print_info("授予管理员同意...")
    cmd = f'az ad app permission admin-consent --id {client_id}'
    output, error = run_command(cmd, "授予管理员同意")
    
    if not error or "already granted" in error.lower():
        print_success("管理员同意已授予")
    else:
        print_warning(f"管理员同意可能需要手动审批")

def save_config(tenant_id, client_id, client_secret):
    """保存配置到.env文件"""
    print(f"\n{Colors.BLUE}=== 保存配置 ==={Colors.RESET}")
    
    env_content = f"""# Azure AD 配置
AZURE_TENANT_ID={tenant_id}
AZURE_CLIENT_ID={client_id}
AZURE_CLIENT_SECRET={client_secret}

# SharePoint 配置
# 请填入您的SharePoint站点URL，格式如下:
# SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite
SHAREPOINT_SITE_URL=https://company.sharepoint.com/sites/yoursite

# 下载配置
DOWNLOAD_PATH=./downloads
MAX_WORKERS=5
CHUNK_SIZE=1048576

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=./logs/sharepoint_downloader.log

# API 重试配置
MAX_RETRIES=3
RETRY_DELAY=2

# 代理配置（可选）
# PROXY=http://proxy.company.com:8080
"""
    
    env_file = Path('.env')
    try:
        env_file.write_text(env_content, encoding='utf-8')
        print_success(f".env 文件已创建")
        print_info("请编辑 .env 文件，添加您的 SharePoint 站点URL")
        return True
    except Exception as e:
        print_error(f"保存.env文件失败: {e}")
        print_info("请手动创建.env文件，内容如下:")
        print(env_content)
        return False

def main():
    """主函数"""
    print(f"\n{Colors.BLUE}╔════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BLUE}║  Azure自动化配置 - SharePoint下载器 ║{Colors.RESET}")
    print(f"{Colors.BLUE}╚════════════════════════════════════╝{Colors.RESET}")
    
    # 检查Azure CLI
    if not check_azure_cli():
        return 1
    
    # 登录
    tenant_id = login_azure()
    if not tenant_id:
        return 1
    
    # 获取租户ID（确认）
    confirmed_tenant_id = get_tenant_id()
    if not confirmed_tenant_id:
        return 1
    
    tenant_id = confirmed_tenant_id
    
    # 创建应用
    client_id = create_app()
    if not client_id:
        return 1
    
    # 创建密钥
    client_secret = create_client_secret(client_id)
    if not client_secret:
        return 1
    
    # 添加权限
    add_api_permissions(client_id)
    
    # 保存配置
    save_config(tenant_id, client_id, client_secret)
    
    # 完成
    print(f"\n{Colors.BLUE}╔════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BLUE}║  配置完成！                         ║{Colors.RESET}")
    print(f"{Colors.BLUE}╚════════════════════════════════════╝{Colors.RESET}")
    
    print(f"\n{Colors.GREEN}✓ 配置已成功保存到 .env 文件{Colors.RESET}")
    print(f"\n下一步:")
    print(f"  1. 编辑 .env 文件，添加 SHAREPOINT_SITE_URL")
    print(f"  2. 运行 verify_setup.py 验证配置")
    print(f"  3. 运行 python main.py --download-all 开始下载")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print_warning("\n操作已取消")
        sys.exit(1)
    except Exception as e:
        print_error(f"\n发生错误: {e}")
        sys.exit(1)
