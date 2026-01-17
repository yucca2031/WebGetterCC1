"""
使用示例
演示如何在自己的代码中使用SharePoint Downloader
"""

from src.auth import SharePointAuthenticator
from src.sharepoint_client import SharePointClient
from src.downloader import FileDownloadManager
from config.config import DOWNLOAD_PATH


def example_1_basic_download():
    """示例1: 基本下载 - 下载所有内容"""
    
    # 创建认证器
    auth = SharePointAuthenticator()
    
    # 创建SharePoint客户端
    client = SharePointClient(auth)
    
    # 创建下载管理器
    downloader = FileDownloadManager(client, DOWNLOAD_PATH)
    
    # 下载所有内容
    stats = downloader.download_all()
    
    print(f"下载完成: {stats}")


def example_2_selective_download():
    """示例2: 选择性下载 - 只下载文档和页面"""
    
    auth = SharePointAuthenticator()
    client = SharePointClient(auth)
    downloader = FileDownloadManager(client, DOWNLOAD_PATH)
    
    # 只下载文档
    print("下载文档...")
    doc_count = downloader.download_files_from_drive()
    
    # 只下载页面
    print("下载页面...")
    page_count = downloader.download_pages()
    
    print(f"总计: 文档 {doc_count} 个, 页面 {page_count} 个")


def example_3_list_content():
    """示例3: 列出内容 - 查看有哪些内容可以下载"""
    
    auth = SharePointAuthenticator()
    client = SharePointClient(auth)
    
    # 获取列表
    print("列表:")
    lists = client.get_lists()
    for list_info in lists:
        print(f"  - {list_info.get('displayName')}")
    
    # 获取页面
    print("\n页面:")
    pages = client.get_all_pages()
    for page in pages:
        print(f"  - {page.get('title')}")
    
    # 获取文件
    print("\n文件:")
    files = client.get_files_in_drive()
    for file_info in files:
        file_type = "文件夹" if "folder" in file_info else "文件"
        print(f"  - [{file_type}] {file_info.get('name')}")


def example_4_custom_download_path():
    """示例4: 自定义下载路径"""
    
    from pathlib import Path
    
    auth = SharePointAuthenticator()
    client = SharePointClient(auth)
    
    # 指定自定义下载路径
    custom_path = Path("./my_downloads")
    downloader = FileDownloadManager(client, str(custom_path))
    
    # 下载到自定义路径
    downloader.download_all()
    
    print(f"文件已下载到: {custom_path}")


def example_5_download_specific_list_attachments():
    """示例5: 下载特定列表的附件"""
    
    auth = SharePointAuthenticator()
    client = SharePointClient(auth)
    downloader = FileDownloadManager(client, DOWNLOAD_PATH)
    
    # 获取所有列表
    lists = client.get_lists()
    
    # 找到特定列表并下载其附件
    for list_info in lists:
        if "Documents" in list_info.get('displayName', ''):
            list_id = list_info.get('id')
            
            # 获取列表中的项目
            items = client.get_items_from_list(list_id)
            
            # 下载每个项目的附件
            for item in items:
                item_id = item.get('id')
                downloader.download_attachments(list_id, item_id)


def example_6_get_file_content():
    """示例6: 获取文件内容并自定义处理"""
    
    auth = SharePointAuthenticator()
    client = SharePointClient(auth)
    
    # 获取文件列表
    files = client.get_files_in_drive()
    
    # 下载并处理每个文件
    for file_info in files:
        if "folder" not in file_info:  # 只处理文件，不是文件夹
            file_id = file_info.get('id')
            file_name = file_info.get('name')
            
            # 下载文件内容
            content = client.download_file(file_id)
            
            if content:
                # 自定义处理（例如：上传到其他系统、处理、分析等）
                print(f"处理文件: {file_name} ({len(content)} 字节)")


if __name__ == "__main__":
    import logging
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # 取消注释以运行特定示例
    # example_1_basic_download()
    # example_2_selective_download()
    # example_3_list_content()
    # example_4_custom_download_path()
    # example_5_download_specific_list_attachments()
    # example_6_get_file_content()
    
    print("请取消注释要运行的示例，然后运行此文件")
