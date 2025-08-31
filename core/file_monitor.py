"""
文件监控模块
监控实验文件夹的文件变化，识别临时文件和最终文件
"""
import os
import time
from typing import Dict, List, Callable, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from .tag_extractor import TagExtractor


class FileMonitorHandler(FileSystemEventHandler):
    """文件系统事件处理器"""
    
    def __init__(self, callback):
        super().__init__()
        self.callback = callback
    
    def on_created(self, event):
        if not event.is_directory:
            self.callback('created', event.src_path)
    
    def on_deleted(self, event):
        if not event.is_directory:
            self.callback('deleted', event.src_path)
    
    def on_modified(self, event):
        if not event.is_directory:
            self.callback('modified', event.src_path)
    
    def on_moved(self, event):
        if not event.is_directory:
            self.callback('moved', event.src_path, event.dest_path)


class FileMonitor(QObject):
    """文件监控器"""
    
    # 定义信号
    file_detected = pyqtSignal(str, str, list)  # 文件路径，状态，标签
    file_status_changed = pyqtSignal(str, str)  # 文件路径，新状态
    monitoring_status_changed = pyqtSignal(bool)  # 监控状态
    
    def __init__(self):
        super().__init__()
        self.observer = None
        self.current_folder = None
        self.monitored_files = {}  # {file_path: {'size': int, 'last_modified': float, 'status': str, 'stable_time': float}}
        self.tag_extractor = TagExtractor()
        
        # 文件稳定性检查定时器
        self.stability_timer = QTimer()
        self.stability_timer.timeout.connect(self._check_file_stability)
        self.stability_timer.start(2000)  # 每2秒检查一次
        
        # 文件稳定等待时间（秒）
        self.stability_wait_time = 5
        
        # 支持的文件扩展名
        self.supported_extensions = {'.dat', '.txt', '.csv', '.log', '.bin', '.raw', '.abf', '.tdms'}
    
    def start_monitoring(self, folder_path: str):
        """开始监控指定文件夹"""
        if self.observer:
            self.stop_monitoring()
        
        if not os.path.exists(folder_path):
            return False
        
        self.current_folder = folder_path
        self.monitored_files = {}
        
        # 创建观察者
        self.observer = Observer()
        handler = FileMonitorHandler(self._on_file_event)
        self.observer.schedule(handler, folder_path, recursive=False)
        self.observer.start()
        
        # 扫描现有文件
        self._scan_existing_files()
        
        self.monitoring_status_changed.emit(True)
        return True
    
    def stop_monitoring(self):
        """停止监控"""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None
        
        self.current_folder = None
        self.monitored_files = {}
        self.monitoring_status_changed.emit(False)
    
    def _scan_existing_files(self):
        """扫描现有文件"""
        if not self.current_folder or not os.path.exists(self.current_folder):
            return
        
        for filename in os.listdir(self.current_folder):
            file_path = os.path.join(self.current_folder, filename)
            if os.path.isfile(file_path) and self._is_supported_file(filename):
                self._add_file_to_monitor(file_path)
                # 对于已存在的文件，检查是否稳定（大于1KB或修改时间超过5秒）
                self._check_existing_file_stability(file_path)
    
    def _is_supported_file(self, filename: str) -> bool:
        """检查文件是否为支持的类型"""
        ext = os.path.splitext(filename)[1].lower()
        return ext in self.supported_extensions
    
    def _add_file_to_monitor(self, file_path: str):
        """添加文件到监控列表"""
        if not os.path.exists(file_path):
            return
        
        stat = os.stat(file_path)
        self.monitored_files[file_path] = {
            'size': stat.st_size,
            'last_modified': stat.st_mtime,
            'status': 'temporary',
            'stable_time': None,
            'tags': []
        }
        
        # 提取标签
        filename = os.path.basename(file_path)
        tags = self.tag_extractor.extract_tags_from_filename(filename)
        self.monitored_files[file_path]['tags'] = tags
        
        self.file_detected.emit(file_path, 'temporary', tags)
        
        # 立即检查新添加文件的稳定性
        self._check_existing_file_stability(file_path)
    
    def _on_file_event(self, event_type: str, src_path: str, dest_path: str = None):
        """处理文件事件"""
        if event_type == 'created':
            filename = os.path.basename(src_path)
            if self._is_supported_file(filename):
                self._add_file_to_monitor(src_path)
        
        elif event_type == 'deleted':
            if src_path in self.monitored_files:
                del self.monitored_files[src_path]
        
        elif event_type == 'modified':
            if src_path in self.monitored_files:
                self._update_file_info(src_path)
        
        elif event_type == 'moved':
            if src_path in self.monitored_files:
                # 更新文件路径
                file_info = self.monitored_files.pop(src_path)
                self.monitored_files[dest_path] = file_info
    
    def _update_file_info(self, file_path: str):
        """更新文件信息"""
        if not os.path.exists(file_path):
            return
        
        stat = os.stat(file_path)
        file_info = self.monitored_files[file_path]
        
        # 检查文件是否发生变化
        if stat.st_size != file_info['size'] or stat.st_mtime != file_info['last_modified']:
            file_info['size'] = stat.st_size
            file_info['last_modified'] = stat.st_mtime
            file_info['stable_time'] = None  # 重置稳定时间
            
            # 如果文件之前是稳定的，现在又变化了，重置为临时状态
            if file_info['status'] == 'final':
                file_info['status'] = 'temporary'
                self.file_status_changed.emit(file_path, 'temporary')
    
    def _check_existing_file_stability(self, file_path: str):
        """检查现有文件的稳定性"""
        if not os.path.exists(file_path) or file_path not in self.monitored_files:
            return
            
        stat = os.stat(file_path)
        current_time = time.time()
        
        # 对于已存在的文件，如果文件大小大于1KB或者修改时间超过5秒，直接设置为稳定
        if stat.st_size > 1024 or (current_time - stat.st_mtime) > self.stability_wait_time:
            self.monitored_files[file_path]['status'] = 'final'
            self.file_status_changed.emit(file_path, 'final')
    
    def _check_file_stability(self):
        """检查文件稳定性"""
        current_time = time.time()
        
        for file_path, file_info in self.monitored_files.items():
            if file_info['status'] == 'temporary':
                if not os.path.exists(file_path):
                    # 文件已被删除
                    continue
                    
                # 检查文件大小和修改时间
                try:
                    stat = os.stat(file_path)
                    # 如果文件大小大于1KB，直接设置为稳定
                    if stat.st_size > 1024:
                        file_info['status'] = 'final'
                        self.file_status_changed.emit(file_path, 'final')
                        continue
                except OSError:
                    continue
                
                if file_info['stable_time'] is None:
                    # 开始计时
                    file_info['stable_time'] = current_time
                elif current_time - file_info['stable_time'] >= self.stability_wait_time:
                    # 文件已稳定
                    file_info['status'] = 'final'
                    self.file_status_changed.emit(file_path, 'final')
    
    def get_monitored_files(self) -> Dict[str, Dict]:
        """获取当前监控的文件列表"""
        return self.monitored_files.copy()
    
    def get_final_files(self) -> List[str]:
        """获取最终文件列表"""
        return [path for path, info in self.monitored_files.items() 
                if info['status'] == 'final']
    
    def get_temporary_files(self) -> List[str]:
        """获取临时文件列表"""
        return [path for path, info in self.monitored_files.items() 
                if info['status'] == 'temporary']
    
    def get_file_info(self, file_path: str) -> Optional[Dict]:
        """获取指定文件的信息"""
        return self.monitored_files.get(file_path)
    
    def is_monitoring(self) -> bool:
        """检查是否正在监控"""
        return self.observer is not None and self.observer.is_alive()
    
    def get_current_folder(self) -> Optional[str]:
        """获取当前监控的文件夹"""
        return self.current_folder
    
    def force_file_final(self, file_path: str):
        """强制设置文件为最终状态"""
        if file_path in self.monitored_files:
            self.monitored_files[file_path]['status'] = 'final'
            self.file_status_changed.emit(file_path, 'final')
    
    def set_stability_wait_time(self, seconds: int):
        """设置文件稳定等待时间"""
        self.stability_wait_time = seconds
    
    def add_supported_extension(self, extension: str):
        """添加支持的文件扩展名"""
        if not extension.startswith('.'):
            extension = '.' + extension
        self.supported_extensions.add(extension.lower())
    
    def remove_supported_extension(self, extension: str):
        """移除支持的文件扩展名"""
        if not extension.startswith('.'):
            extension = '.' + extension
        self.supported_extensions.discard(extension.lower())
    
    def refresh_monitoring(self):
        """手动刷新监控状态，重新扫描文件"""
        if self.current_folder:
            self._scan_existing_files()
            # 立即检查所有文件的稳定性
            self._check_file_stability()
