"""
辅助工具模块
包含常用的辅助函数和工具类
"""
import os
import json
import shutil
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Union, Tuple


def ensure_directory_exists(directory_path: str) -> bool:
    """确保目录存在，如果不存在则创建"""
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception as e:
        print(f"创建目录失败 {directory_path}: {e}")
        return False


def get_file_size_human_readable(file_path: str) -> str:
    """获取文件大小的人类可读格式"""
    try:
        size = os.path.getsize(file_path)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    except:
        return "Unknown"


def get_file_modification_time(file_path: str) -> Optional[str]:
    """获取文件修改时间的格式化字符串"""
    try:
        timestamp = os.path.getmtime(file_path)
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")
    except:
        return None


def calculate_file_hash(file_path: str, algorithm: str = 'md5') -> Optional[str]:
    """计算文件哈希值"""
    try:
        hash_obj = hashlib.new(algorithm)
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    except Exception as e:
        print(f"计算文件哈希失败 {file_path}: {e}")
        return None


def backup_file(file_path: str, backup_dir: str = None) -> Optional[str]:
    """备份文件"""
    if not os.path.exists(file_path):
        return None
    
    if backup_dir is None:
        backup_dir = os.path.dirname(file_path)
    
    ensure_directory_exists(backup_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(file_path)
    name, ext = os.path.splitext(filename)
    backup_filename = f"{name}_backup_{timestamp}{ext}"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        shutil.copy2(file_path, backup_path)
        return backup_path
    except Exception as e:
        print(f"备份文件失败: {e}")
        return None


def load_json_config(config_path: str, default_config: Dict = None) -> Dict:
    """加载JSON配置文件"""
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
    
    return default_config or {}


def save_json_config(config: Dict, config_path: str) -> bool:
    """保存JSON配置文件"""
    try:
        # 确保目录存在
        ensure_directory_exists(os.path.dirname(config_path))
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"保存配置文件失败: {e}")
        return False


def format_datetime(dt: Union[datetime, str], format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """格式化日期时间"""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except:
            return dt
    
    if isinstance(dt, datetime):
        return dt.strftime(format_str)
    
    return str(dt)


def parse_datetime(datetime_str: str) -> Optional[datetime]:
    """解析日期时间字符串"""
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%d",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(datetime_str, fmt)
        except ValueError:
            continue
    
    return None


def get_relative_time_string(dt: datetime) -> str:
    """获取相对时间字符串"""
    now = datetime.now()
    diff = now - dt
    
    if diff.days > 0:
        if diff.days == 1:
            return "1 day ago"
        else:
            return f"{diff.days} days ago"
    
    hours = diff.seconds // 3600
    if hours > 0:
        if hours == 1:
            return "1 hour ago"
        else:
            return f"{hours} hours ago"
    
    minutes = (diff.seconds % 3600) // 60
    if minutes > 0:
        if minutes == 1:
            return "1 minute ago"
        else:
            return f"{minutes} minutes ago"
    
    return "Just now"


def sanitize_filename(filename: str) -> str:
    """清理文件名，移除不合法字符"""
    import re
    # 移除或替换不合法的文件名字符
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = filename.strip('. ')
    return filename if filename else 'unnamed'


def get_unique_filename(directory: str, base_name: str, extension: str = "") -> str:
    """获取唯一的文件名，避免重名"""
    counter = 1
    filename = base_name + extension
    full_path = os.path.join(directory, filename)
    
    while os.path.exists(full_path):
        name_part = f"{base_name}_{counter}"
        filename = name_part + extension
        full_path = os.path.join(directory, filename)
        counter += 1
    
    return filename


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """截断文本到指定长度"""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def clean_text(text: str) -> str:
    """清理文本，移除多余的空白字符"""
    import re
    # 移除开头和结尾的空白
    text = text.strip()
    # 将多个连续的空白字符替换为单个空格
    text = re.sub(r'\s+', ' ', text)
    return text


def validate_file_extension(filename: str, allowed_extensions: List[str]) -> bool:
    """验证文件扩展名是否在允许列表中"""
    if not filename:
        return False
    
    ext = os.path.splitext(filename)[1].lower()
    allowed_extensions_lower = [e.lower() for e in allowed_extensions]
    
    return ext in allowed_extensions_lower


def get_folder_size(folder_path: str) -> int:
    """获取文件夹总大小（字节）"""
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(folder_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                if os.path.exists(filepath):
                    total_size += os.path.getsize(filepath)
    except Exception as e:
        print(f"计算文件夹大小失败: {e}")
    
    return total_size


def find_files_by_pattern(directory: str, pattern: str, recursive: bool = True) -> List[str]:
    """根据模式查找文件"""
    import fnmatch
    matches = []
    
    try:
        if recursive:
            for root, dirnames, filenames in os.walk(directory):
                for filename in fnmatch.filter(filenames, pattern):
                    matches.append(os.path.join(root, filename))
        else:
            filenames = os.listdir(directory)
            for filename in fnmatch.filter(filenames, pattern):
                matches.append(os.path.join(directory, filename))
    except Exception as e:
        print(f"搜索文件失败: {e}")
    
    return matches


class FileWatcher:
    """简单的文件变化监控器"""
    
    def __init__(self):
        self.watched_files = {}  # {file_path: last_modified_time}
    
    def add_file(self, file_path: str):
        """添加要监控的文件"""
        if os.path.exists(file_path):
            self.watched_files[file_path] = os.path.getmtime(file_path)
    
    def remove_file(self, file_path: str):
        """移除监控的文件"""
        self.watched_files.pop(file_path, None)
    
    def check_changes(self) -> List[str]:
        """检查文件变化，返回变化的文件列表"""
        changed_files = []
        
        for file_path in list(self.watched_files.keys()):
            if not os.path.exists(file_path):
                # 文件被删除
                changed_files.append(file_path)
                del self.watched_files[file_path]
            else:
                current_mtime = os.path.getmtime(file_path)
                if current_mtime != self.watched_files[file_path]:
                    # 文件被修改
                    changed_files.append(file_path)
                    self.watched_files[file_path] = current_mtime
        
        return changed_files


class PerformanceTimer:
    """简单的性能计时器"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
    
    def start(self):
        """开始计时"""
        self.start_time = datetime.now()
        self.end_time = None
    
    def stop(self) -> float:
        """停止计时，返回耗时（秒）"""
        self.end_time = datetime.now()
        if self.start_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
    
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = self.stop()
        print(f"执行耗时: {elapsed:.3f}秒")


def batch_process_files(file_paths: List[str], process_func, 
                       batch_size: int = 10, show_progress: bool = True) -> List:
    """批量处理文件"""
    results = []
    total = len(file_paths)
    
    for i in range(0, total, batch_size):
        batch = file_paths[i:i + batch_size]
        
        if show_progress:
            progress = (i + len(batch)) / total * 100
            print(f"处理进度: {progress:.1f}% ({i + len(batch)}/{total})")
        
        for file_path in batch:
            try:
                result = process_func(file_path)
                results.append(result)
            except Exception as e:
                print(f"处理文件失败 {file_path}: {e}")
                results.append(None)
    
    return results


def create_experiment_backup(experiment_folder: str, backup_location: str = None) -> Optional[str]:
    """创建实验文件夹的完整备份"""
    if not os.path.exists(experiment_folder):
        return None
    
    if backup_location is None:
        backup_location = os.path.dirname(experiment_folder)
    
    ensure_directory_exists(backup_location)
    
    experiment_name = os.path.basename(experiment_folder)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{experiment_name}_backup_{timestamp}"
    backup_path = os.path.join(backup_location, backup_name)
    
    try:
        shutil.copytree(experiment_folder, backup_path)
        return backup_path
    except Exception as e:
        print(f"创建实验备份失败: {e}")
        return None
