"""
配置验证脚本
用于验证环境和配置是否正确设置
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# 颜色输出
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

def check_python_version():
    """检查Python版本"""
    print(f"\n{Colors.BLUE}=== 检查Python版本 ==={Colors.RESET}")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major >= 3 and version.minor >= 7:
        print_success(f"Python版本: {version_str}")
        return True
    else:
        print_error(f"Python版本过低: {version_str} (需要 >= 3.7)")
        return False

def check_dependencies():
    """检查依赖安装"""
    print(f"\n{Colors.BLUE}=== 检查依赖 ==={Colors.RESET}")
    
    required_packages = {
        'requests': 'requests',
        'dotenv': 'python-dotenv',
        'urllib3': 'urllib3'
    }
    
    all_ok = True
    for module, package_name in required_packages.items():
        try:
            __import__(module)
            print_success(f"已安装: {package_name}")
        except ImportError:
            print_error(f"未安装: {package_name}")
            print_info(f"运行: pip install {package_name}")
            all_ok = False
    
    return all_ok

def check_env_file():
    """检查.env文件"""
    print(f"\n{Colors.BLUE}=== 检查配置文件 ==={Colors.RESET}")
    
    env_file = Path('.env')
    env_example = Path('.env.example')
    
    if env_file.exists():
        print_success(".env 文件存在")
        return True
    else:
        print_error(".env 文件不存在")
        if env_example.exists():
            print_info("请复制 .env.example 为 .env 并填入配置:")
            print_info("cp .env.example .env")
        return False

def check_configuration():
    """检查配置内容"""
    print(f"\n{Colors.BLUE}=== 检查配置内容 ==={Colors.RESET}")
    
    load_dotenv()
    
    required_configs = {
        'AZURE_TENANT_ID': 'Azure租户ID',
        'AZURE_CLIENT_ID': 'Azure应用ID',
        'AZURE_CLIENT_SECRET': 'Azure应用密钥',
        'SHAREPOINT_SITE_URL': 'SharePoint站点URL'
    }
    
    all_ok = True
    for config_key, config_desc in required_configs.items():
        value = os.getenv(config_key)
        
        if not value:
            print_error(f"缺少配置: {config_desc} ({config_key})")
            all_ok = False
        elif value.startswith('your-'):
            print_warning(f"未配置: {config_desc} ({config_key})")
            all_ok = False
        else:
            # 隐藏敏感信息
            if 'SECRET' in config_key:
                display_value = '***' + value[-4:]
            elif 'ID' in config_key and len(value) > 8:
                display_value = value[:8] + '...'
            else:
                display_value = value
            
            print_success(f"{config_desc}: {display_value}")
    
    return all_ok

def check_directories():
    """检查目录结构"""
    print(f"\n{Colors.BLUE}=== 检查目录结构 ==={Colors.RESET}")
    
    required_dirs = [
        'src',
        'config',
        'downloads'
    ]
    
    all_ok = True
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists() and dir_path.is_dir():
            print_success(f"目录存在: {dir_name}/")
        else:
            print_error(f"目录缺失: {dir_name}/")
            all_ok = False
    
    return all_ok

def check_files():
    """检查关键文件"""
    print(f"\n{Colors.BLUE}=== 检查关键文件 ==={Colors.RESET}")
    
    required_files = [
        'main.py',
        'requirements.txt',
        'README.md',
        'src/auth.py',
        'src/sharepoint_client.py',
        'src/downloader.py',
        'config/config.py'
    ]
    
    all_ok = True
    for file_name in required_files:
        file_path = Path(file_name)
        if file_path.exists() and file_path.is_file():
            print_success(f"文件存在: {file_name}")
        else:
            print_error(f"文件缺失: {file_name}")
            all_ok = False
    
    return all_ok

def test_authentication():
    """测试认证"""
    print(f"\n{Colors.BLUE}=== 测试认证 ==={Colors.RESET}")
    
    try:
        from src.auth import SharePointAuthenticator
        from config.config import TENANT_ID, CLIENT_ID, CLIENT_SECRET
        
        if not all([TENANT_ID, CLIENT_ID, CLIENT_SECRET]):
            print_warning("认证配置不完整，跳过认证测试")
            return False
        
        auth = SharePointAuthenticator()
        token = auth.get_access_token()
        
        if token:
            print_success("认证成功！能够获取访问令牌")
            return True
        else:
            print_error("认证失败！无法获取访问令牌")
            print_info("检查Azure AD凭证是否正确")
            return False
            
    except Exception as e:
        print_error(f"认证测试出错: {e}")
        return False

def main():
    """主函数"""
    print(f"\n{Colors.BLUE}╔════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BLUE}║  SharePoint 下载器 - 配置验证      ║{Colors.RESET}")
    print(f"{Colors.BLUE}╚════════════════════════════════════╝{Colors.RESET}")
    
    checks = [
        ("Python版本", check_python_version),
        ("依赖安装", check_dependencies),
        ("配置文件", check_env_file),
        ("配置内容", check_configuration),
        ("目录结构", check_directories),
        ("关键文件", check_files),
    ]
    
    results = {}
    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print_error(f"{check_name} 检查失败: {e}")
            results[check_name] = False
    
    # 最后测试认证（可选）
    print(f"\n{Colors.BLUE}=== 测试认证 (可选) ==={Colors.RESET}")
    print_info("如果配置正确，尝试测试认证...")
    try:
        test_authentication()
    except Exception as e:
        print_warning(f"认证测试失败（这可能是正常的）: {e}")
    
    # 总结
    print(f"\n{Colors.BLUE}╔════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BLUE}║  检查结果总结                      ║{Colors.RESET}")
    print(f"{Colors.BLUE}╚════════════════════════════════════╝{Colors.RESET}")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check_name, result in results.items():
        status = f"{Colors.GREEN}✓ 通过{Colors.RESET}" if result else f"{Colors.RED}✗ 失败{Colors.RESET}"
        print(f"{status} - {check_name}")
    
    print(f"\n总体进度: {passed}/{total} 检查通过")
    
    if passed == total:
        print(f"\n{Colors.GREEN}✓ 所有检查通过！您可以开始使用应用了。{Colors.RESET}")
        print(f"\n运行以下命令开始下载:")
        print(f"  {Colors.YELLOW}python main.py --download-all{Colors.RESET}")
        return 0
    else:
        failed_checks = [name for name, result in results.items() if not result]
        print(f"\n{Colors.RED}✗ 存在未通过的检查:{Colors.RESET}")
        for check in failed_checks:
            print(f"  - {check}")
        print(f"\n请解决上述问题后再运行应用。")
        print(f"查看 README.md 或 QUICKSTART.md 获取帮助。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
