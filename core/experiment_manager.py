"""
实验管理模块
管理实验项目、实验组和相关操作
"""
import os
import json
from typing import List, Dict, Optional, Tuple
from .database_manager import DatabaseManager
from .file_monitor import FileMonitor


class ExperimentManager:
    """实验管理器"""
    
    def __init__(self):
        self.current_experiment_id = None
        self.current_group_id = None
        self.experiment_folder = None
        self.database_manager = None
        self.file_monitor = FileMonitor()
        
        # 配置文件路径
        self.config_file = os.path.expanduser('~/.experiment_recorder_config.json')
        self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.recent_experiments = config.get('recent_experiments', [])
            except:
                self.recent_experiments = []
        else:
            self.recent_experiments = []
    
    def save_config(self):
        """保存配置文件"""
        config = {
            'recent_experiments': self.recent_experiments,
            'current_experiment_folder': self.experiment_folder
        }
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def set_experiment_folder(self, folder_path: str) -> bool:
        """设置实验文件夹"""
        if not os.path.exists(folder_path):
            return False
        
        self.experiment_folder = folder_path
        self.database_manager = DatabaseManager(folder_path)
        
        # 添加到最近实验列表
        if folder_path not in self.recent_experiments:
            self.recent_experiments.insert(0, folder_path)
            # 只保留最近10个
            self.recent_experiments = self.recent_experiments[:10]
            self.save_config()
        
        # 创建或获取实验记录
        experiment_name = os.path.basename(folder_path)
        self.current_experiment_id = self.database_manager.create_experiment(
            experiment_name, folder_path
        )
        
        return True
    
    def create_new_group(self, group_name: str = None) -> Tuple[bool, str]:
        """创建新的实验组"""
        if not self.experiment_folder or not self.database_manager:
            return False, "No experiment folder selected"
        
        if not group_name:
            # 自动生成组名
            existing_groups = self.get_groups()
            group_num = len(existing_groups) + 1
            group_name = f"Group_{group_num:03d}"
        
        # 创建组文件夹
        group_folder = os.path.join(self.experiment_folder, group_name)
        if os.path.exists(group_folder):
            return False, f"Group folder {group_name} already exists"
        
        try:
            os.makedirs(group_folder)
        except Exception as e:
            return False, f"Failed to create group folder: {e}"
        
        # 在数据库中创建组记录
        self.current_group_id = self.database_manager.create_group(
            self.current_experiment_id, group_name, group_folder
        )
        
        # 开始监控新组文件夹
        self.file_monitor.start_monitoring(group_folder)
        
        return True, group_name
    
    def switch_to_group(self, group_id: int) -> bool:
        """切换到指定实验组"""
        if not self.database_manager:
            return False
        
        groups = self.get_groups()
        target_group = next((g for g in groups if g['id'] == group_id), None)
        
        if not target_group:
            return False
        
        self.current_group_id = group_id
        
        # 开始监控组文件夹
        group_folder = target_group['folder_path']
        if os.path.exists(group_folder):
            self.file_monitor.start_monitoring(group_folder)
            return True
        else:
            return False
    
    def get_groups(self) -> List[Dict]:
        """获取当前实验的所有组"""
        if not self.database_manager or not self.current_experiment_id:
            return []
        
        return self.database_manager.get_groups_by_experiment(self.current_experiment_id)
    
    def get_current_group_files(self) -> List[Dict]:
        """获取当前组的所有文件"""
        if not self.database_manager or not self.current_group_id:
            return []
        
        return self.database_manager.get_files_by_group(self.current_group_id)
    
    def add_record(self, file_id: int, content: str, quick_tags: List[str] = None) -> int:
        """添加实验记录"""
        if not self.database_manager:
            return 0
        
        return self.database_manager.add_record(file_id, content, quick_tags)
    
    def update_record(self, record_id: int, content: str, quick_tags: List[str] = None):
        """更新实验记录"""
        if self.database_manager:
            self.database_manager.update_record(record_id, content, quick_tags)
    
    def delete_record(self, record_id: int):
        """删除实验记录"""
        if self.database_manager:
            self.database_manager.delete_record(record_id)
    
    def get_records(self, file_id: int = None) -> List[Dict]:
        """获取记录列表"""
        if not self.database_manager:
            return []
        
        if file_id:
            return self.database_manager.get_records_by_file(file_id)
        else:
            return self.database_manager.get_all_records_with_files(self.current_group_id)
    
    def search_records(self, keyword: str) -> List[Dict]:
        """搜索记录"""
        if not self.database_manager:
            return []
        
        return self.database_manager.search_records(keyword, self.current_group_id)
    
    def on_file_detected(self, file_path: str, status: str, tags: List[str]):
        """处理文件检测事件"""
        if not self.database_manager or not self.current_group_id:
            return
        
        filename = os.path.basename(file_path)
        
        # 检查文件是否已存在于数据库
        existing_files = self.get_current_group_files()
        existing_file = next((f for f in existing_files if f['filename'] == filename), None)
        
        if not existing_file:
            # 添加新文件记录（不再传递status参数）
            self.database_manager.add_data_file(
                self.current_group_id, filename, file_path, tags
            )
    
    def on_file_status_changed(self, file_path: str, new_status: str):
        """处理文件状态变化事件（简化处理）"""
        # 不再更新文件状态，仅保留接口兼容性
        pass
    
    def get_recent_experiments(self) -> List[str]:
        """获取最近使用的实验"""
        # 过滤掉不存在的路径
        valid_experiments = [path for path in self.recent_experiments if os.path.exists(path)]
        if len(valid_experiments) != len(self.recent_experiments):
            self.recent_experiments = valid_experiments
            self.save_config()
        
        return valid_experiments
    
    def get_current_experiment_id(self) -> Optional[int]:
        """获取当前实验ID"""
        return self.current_experiment_id
    
    def get_current_group_id(self) -> Optional[int]:
        """获取当前组ID"""
        return self.current_group_id
    
    def get_experiment_folder(self) -> Optional[str]:
        """获取实验文件夹路径"""
        return self.experiment_folder
    
    def get_file_monitor(self) -> FileMonitor:
        """获取文件监控器"""
        return self.file_monitor
    
    def cleanup(self):
        """清理资源"""
        if self.file_monitor:
            self.file_monitor.stop_monitoring()
        self.save_config()
    
    def update_group_path(self, group_id: int, new_folder_path: str) -> Tuple[bool, str]:
        """更新组的文件夹路径"""
        if not self.database_manager:
            return False, "No database connection"
        
        # 检查新路径是否存在
        if not os.path.exists(new_folder_path):
            return False, "Selected folder does not exist"
        
        # 检查新路径是否是目录
        if not os.path.isdir(new_folder_path):
            return False, "Selected path is not a directory"
        
        # 获取当前组信息
        current_group = self.database_manager.get_group_by_id(group_id)
        if not current_group:
            return False, "Group not found"
        
        # 更新数据库中的路径
        success = self.database_manager.update_group_path(group_id, new_folder_path)
        if not success:
            return False, "Failed to update database"
        
        # 如果这是当前活动组，更新文件监控
        if group_id == self.current_group_id:
            self.file_monitor.stop_monitoring()
            self.file_monitor.start_monitoring(new_folder_path)
        
        return True, f"Group path updated to: {os.path.basename(new_folder_path)}"
    
    def get_current_group_info(self) -> Optional[Dict]:
        """获取当前组信息"""
        if not self.database_manager or not self.current_group_id:
            return None
        return self.database_manager.get_group_by_id(self.current_group_id)
    
    def scan_and_import_existing_groups(self) -> List[str]:
        """扫描并导入现有的组文件夹"""
        if not self.experiment_folder or not self.database_manager:
            return []
        
        imported_groups = []
        existing_groups = {g['name']: g for g in self.get_groups()}
        
        # 扫描实验文件夹下的所有子目录
        try:
            for item in os.listdir(self.experiment_folder):
                item_path = os.path.join(self.experiment_folder, item)
                
                # 只处理目录，跳过文件和隐藏文件夹
                if os.path.isdir(item_path) and not item.startswith('.'):
                    # 如果这个组不存在于数据库中，则创建它
                    if item not in existing_groups:
                        group_id = self.database_manager.create_group(
                            self.current_experiment_id, item, item_path
                        )
                        imported_groups.append(item)
                        
        except Exception as e:
            print(f"扫描组文件夹失败: {e}")
        
        return imported_groups
    
    def get_available_group_folders(self) -> List[Dict]:
        """获取实验文件夹下所有可用的目录作为潜在的组"""
        if not self.experiment_folder:
            return []
        
        available_folders = []
        existing_groups = {g['name']: g for g in self.get_groups()}
        
        try:
            for item in os.listdir(self.experiment_folder):
                item_path = os.path.join(self.experiment_folder, item)
                
                # 只处理目录，跳过文件和隐藏文件夹
                if os.path.isdir(item_path) and not item.startswith('.'):
                    if item in existing_groups:
                        # 已存在的组
                        group_info = existing_groups[item]
                        available_folders.append({
                            'name': item,
                            'path': item_path,
                            'is_existing_group': True,
                            'group_id': group_info['id']
                        })
                    else:
                        # 未导入的文件夹
                        available_folders.append({
                            'name': item,
                            'path': item_path,
                            'is_existing_group': False,
                            'group_id': None
                        })
        
        except Exception as e:
            print(f"获取可用文件夹失败: {e}")
        
        return available_folders
    
    def _format_local_time(self, time_str: str) -> str:
        """将UTC时间转换为本地时间"""
        if not time_str:
            return ''
        try:
            from datetime import datetime, timezone
            # 尝试解析时间字符串
            if 'T' in time_str:  # ISO格式
                dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
            else:  # SQLite CURRENT_TIMESTAMP格式
                dt = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
                dt = dt.replace(tzinfo=timezone.utc)  # 设置为UTC
            
            # 转换为本地时间
            local_dt = dt.astimezone()
            return local_dt.strftime('%Y-%m-%d %H:%M:%S')
        except (ValueError, TypeError) as e:
            print(f"时间转换失败: {time_str}, 错误: {e}")
            return time_str  # 返回原始字符串
    
    def export_records(self, file_path: str, format_type: str = 'excel', group_id: int = None) -> bool:
        """导出实验记录到Excel或TXT文件"""
        if not self.database_manager:
            return False
        
        try:
            if format_type == 'excel':
                return self._export_to_excel(file_path, group_id)
            elif format_type == 'txt':
                return self._export_to_txt(file_path, group_id)
            else:
                return False
        except Exception as e:
            print(f"导出失败: {e}")
            return False
    
    def _export_to_excel(self, file_path: str, group_id: int = None) -> bool:
        """导出到Excel文件"""
        try:
            import pandas as pd
            from .tag_extractor import TagExtractor
            
            tag_extractor = TagExtractor()
            
            # 获取所有记录
            records = self.database_manager.get_all_records_with_files(group_id)
            
            if not records:
                return False
            
            # 按组分类记录
            groups_dict = {}
            for record in records:
                group_name = record.get('group_name', 'Unknown')
                if group_name not in groups_dict:
                    groups_dict[group_name] = []
                groups_dict[group_name].append(record)
            
            # 创建Excel写入器，合并所有数据到一个工作表
            all_data_rows = []
            max_tag_count = 0  # 找到最大的tag数量
            
            # 先找到最多的tag数量，以确定需要多少个Tag列
            for group_name in groups_dict.keys():
                tags = tag_extractor.extract_tags_from_group_name(group_name)
                max_tag_count = max(max_tag_count, len(tags))
            
            # 准备所有数据
            for group_name, group_records in groups_dict.items():
                # 准备该组的数据
                for record in group_records:
                    # 提取标签
                    extract_tags = tag_extractor.extract_tags_from_group_name(group_name)
                    
                    # 创建记录行 - 按用户要求的列顺序
                    row = {'Group': group_name}
                    
                    # 添加提取的标签列（使用统一的Tag列数量）
                    for i in range(max_tag_count):
                        tag_value = extract_tags[i] if i < len(extract_tags) else ''
                        row[f'Tag_{i+1}'] = tag_value
                    
                    # 添加其他列（时间转换为本地时间）
                    row.update({
                        'File Name': record.get('filename', ''),
                        'Content': record.get('content', ''),
                        'Quick Tags': ', '.join(record.get('quick_tags', [])),
                        'Create Time': self._format_local_time(record.get('recorded_time', '')),
                        'Modified Time': self._format_local_time(record.get('modified_time', ''))
                    })
                    
                    all_data_rows.append(row)
            
            # 创建DataFrame并写入Excel
            if all_data_rows:
                df = pd.DataFrame(all_data_rows)
                
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='Records', index=False)
                    
                    # 设置列宽
                    workbook = writer.book
                    worksheet = writer.sheets['Records']
                    
                    for idx, col in enumerate(df.columns):
                        max_length = max(df[col].astype(str).map(len).max(), len(col))
                        worksheet.column_dimensions[chr(65 + idx)].width = min(max_length + 2, 50)
            
            return True
            
        except ImportError:
            print("缺少pandas或openpyxl库，无法导出Excel文件")
            return False
        except Exception as e:
            print(f"Excel导出失败: {e}")
            return False
    
    def _export_to_txt(self, file_path: str, group_id: int = None) -> bool:
        """导出到TXT文件"""
        try:
            from .tag_extractor import TagExtractor
            
            tag_extractor = TagExtractor()
            records = self.database_manager.get_all_records_with_files(group_id)
            
            if not records:
                return False
            
            with open(file_path, 'w', encoding='utf-8') as f:
                # 写入头部信息（使用本地时间）
                experiment_name = os.path.basename(self.experiment_folder) if self.experiment_folder else 'Unknown'
                f.write(f"Experiment: {experiment_name}\n")
                from datetime import datetime
                local_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"Export Time: {local_time}\n")
                f.write(f"Total Records: {len(records)}\n")
                f.write("=" * 80 + "\n\n")
                
                # 按组分类
                groups_dict = {}
                for record in records:
                    group_name = record.get('group_name', 'Unknown')
                    if group_name not in groups_dict:
                        groups_dict[group_name] = []
                    groups_dict[group_name].append(record)
                
                # 写入每个组的记录
                for group_name, group_records in groups_dict.items():
                    f.write(f"Group: {group_name}\n")
                    
                    # 提取标签
                    extract_tags = tag_extractor.extract_tags_from_group_name(group_name)
                    if extract_tags:
                        f.write(f"Extract Tags: {', '.join(extract_tags)}\n")
                    
                    f.write("-" * 60 + "\n")
                    
                    # 写入记录
                    for i, record in enumerate(group_records, 1):
                        f.write(f"  Record {i}:\n")
                        f.write(f"    File: {record.get('filename', '')}\n")
                        f.write(f"    Time: {self._format_local_time(record.get('recorded_time', ''))}\n")
                        f.write(f"    Quick Tags: {', '.join(record.get('quick_tags', []))}\n")
                        f.write(f"    Content: {record.get('content', '')}\n")
                        f.write("\n")
                    
                    f.write("\n")
            
            return True
            
        except Exception as e:
            print(f"TXT导出失败: {e}")
            return False
