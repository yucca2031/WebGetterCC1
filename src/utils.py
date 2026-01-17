"""
工具函数模块
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class Statistics:
    """下载统计类"""

    def __init__(self):
        self.start_time = datetime.now()
        self.end_time = None
        self.stats = {
            "documents": 0,
            "pages": 0,
            "attachments": 0,
            "total_files": 0,
            "total_size_mb": 0.0,
            "success": 0,
            "failed": 0,
            "skipped": 0
        }

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        duration = (self.end_time or datetime.now()) - self.start_time
        return {
            **self.stats,
            "start_time": self.start_time.isoformat(),
            "end_time": (self.end_time or datetime.now()).isoformat(),
            "duration_seconds": duration.total_seconds()
        }

    def to_json(self) -> str:
        """转换为JSON"""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    def save_to_file(self, file_path: Path):
        """保存到文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.to_json())
            logger.info(f"✓ 统计信息已保存: {file_path}")
        except Exception as e:
            logger.error(f"✗ 保存统计信息失败: {e}")


def format_size(bytes_size: int) -> str:
    """
    格式化文件大小
    Args:
        bytes_size: 字节数
    Returns:
        格式化的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


def get_directory_size(path: Path) -> int:
    """
    获取目录大小
    Args:
        path: 目录路径
    Returns:
        字节数
    """
    total_size = 0
    try:
        for entry in path.rglob('*'):
            if entry.is_file():
                total_size += entry.stat().st_size
    except Exception as e:
        logger.error(f"✗ 计算目录大小失败: {e}")
    return total_size


def cleanup_old_files(directory: Path, days: int = 30):
    """
    清理指定天数之前的文件
    Args:
        directory: 目录路径
        days: 天数
    """
    from datetime import timedelta
    
    cutoff_time = datetime.now() - timedelta(days=days)
    removed_count = 0
    
    try:
        for entry in directory.rglob('*'):
            if entry.is_file():
                modification_time = datetime.fromtimestamp(entry.stat().st_mtime)
                if modification_time < cutoff_time:
                    entry.unlink()
                    removed_count += 1
                    logger.info(f"✓ 删除文件: {entry}")
        
        logger.info(f"✓ 共删除 {removed_count} 个文件")
    except Exception as e:
        logger.error(f"✗ 清理文件失败: {e}")


def validate_configuration(config_dict: Dict[str, str]) -> List[str]:
    """
    验证配置
    Args:
        config_dict: 配置字典
    Returns:
        错误列表
    """
    errors = []
    required_fields = ['AZURE_TENANT_ID', 'AZURE_CLIENT_ID', 'AZURE_CLIENT_SECRET', 'SHAREPOINT_SITE_URL']
    
    for field in required_fields:
        if not config_dict.get(field):
            errors.append(f"缺少配置项: {field}")
    
    # 验证URL格式
    sharepoint_url = config_dict.get('SHAREPOINT_SITE_URL', '')
    if sharepoint_url and not sharepoint_url.startswith('https://'):
        errors.append(f"SHAREPOINT_SITE_URL 必须以 https:// 开头")
    
    return errors


def print_summary(stats: Dict) -> None:
    """
    打印下载总结
    Args:
        stats: 统计信息字典
    """
    print("\n" + "=" * 60)
    print("下载完成总结".center(60))
    print("=" * 60)
    
    for key, value in stats.items():
        if key.endswith('_mb'):
            print(f"{key:.<40} {value:.2f} MB")
        elif key.endswith('_seconds'):
            hours = int(value // 3600)
            minutes = int((value % 3600) // 60)
            seconds = int(value % 60)
            print(f"{key:.<40} {hours}h {minutes}m {seconds}s")
        else:
            print(f"{key:.<40} {value}")
    
    print("=" * 60 + "\n")
