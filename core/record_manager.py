"""
记录管理模块
管理实验记录的增删改查操作
"""
from typing import List, Dict, Optional, Tuple
from datetime import datetime


class RecordManager:
    """记录管理器"""
    
    def __init__(self, database_manager):
        self.database_manager = database_manager
        
        # 快捷标签定义
        self.quick_tags = ['Signals', 'Noise', 'Fluctuations', 'None']
    
    def get_quick_tags(self) -> List[str]:
        """获取快捷标签定义"""
        return self.quick_tags.copy()
    
    def get_all_quick_tags(self) -> List[str]:
        """获取所有快捷标签的列表"""
        return self.quick_tags.copy()
    
    def add_record(self, file_id: int, content: str, quick_tags: List[str] = None) -> int:
        """添加新记录"""
        if not content.strip():
            raise ValueError("Record content cannot be empty")
        
        # 验证快捷标签
        if quick_tags:
            valid_tags = self.get_all_quick_tags()
            invalid_tags = [tag for tag in quick_tags if tag not in valid_tags]
            if invalid_tags:
                print(f"Warning: Invalid quick tags: {invalid_tags}")
                # 过滤掉无效标签
                quick_tags = [tag for tag in quick_tags if tag in valid_tags]
        
        return self.database_manager.add_record(file_id, content, quick_tags)
    
    def update_record(self, record_id: int, content: str, quick_tags: List[str] = None):
        """更新记录"""
        if not content.strip():
            raise ValueError("Record content cannot be empty")
        
        # 验证快捷标签
        if quick_tags:
            valid_tags = self.get_all_quick_tags()
            quick_tags = [tag for tag in quick_tags if tag in valid_tags]
        
        self.database_manager.update_record(record_id, content, quick_tags)
    
    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        try:
            self.database_manager.delete_record(record_id)
            return True
        except Exception as e:
            print(f"删除记录失败: {e}")
            return False
    
    def get_record_by_id(self, record_id: int) -> Optional[Dict]:
        """根据ID获取记录"""
        # 这里需要在数据库管理器中添加相应方法
        # 临时实现：通过搜索所有记录来查找
        all_records = self.database_manager.get_all_records_with_files()
        for record in all_records:
            if record['id'] == record_id:
                return record
        return None
    
    def get_records_by_file(self, file_id: int) -> List[Dict]:
        """获取指定文件的所有记录"""
        return self.database_manager.get_records_by_file(file_id)
    
    def get_records_by_group(self, group_id: int = None) -> List[Dict]:
        """获取指定组的所有记录，如果group_id为None则获取所有记录"""
        if group_id is None:
            # 获取整个实验的所有记录
            return self.database_manager.get_all_records_with_files()
        else:
            # 获取指定组的记录
            return self.database_manager.get_all_records_with_files(group_id)
    
    def search_records(self, keyword: str, group_id: int = None) -> List[Dict]:
        """搜索记录，如果group_id为None则在所有组中搜索"""
        if not keyword.strip():
            return []
        
        return self.database_manager.search_records(keyword.strip(), group_id)
    
    def filter_records_by_tags(self, records: List[Dict], tags: List[str]) -> List[Dict]:
        """按标签过滤记录"""
        if not tags:
            return records
        
        filtered_records = []
        for record in records:
            record_tags = record.get('quick_tags', [])
            # 检查是否包含任一指定标签
            if any(tag in record_tags for tag in tags):
                filtered_records.append(record)
        
        return filtered_records
    
    # 移除文件状态筛选功能，不再支持
    
    def filter_records_by_date_range(self, records: List[Dict], start_date: str, end_date: str) -> List[Dict]:
        """按日期范围过滤记录"""
        try:
            start_dt = datetime.fromisoformat(start_date)
            end_dt = datetime.fromisoformat(end_date)
        except ValueError:
            return records
        
        filtered_records = []
        for record in records:
            try:
                record_dt = datetime.fromisoformat(record['recorded_time'])
                if start_dt <= record_dt <= end_dt:
                    filtered_records.append(record)
            except (ValueError, KeyError):
                continue
        
        return filtered_records
    
    def get_record_statistics(self, group_id: int = None) -> Dict:
        """获取记录统计信息"""
        records = self.get_records_by_group(group_id)
        
        stats = {
            'total_records': len(records),
            'records_by_quick_tags': {},
            'records_by_date': {},
            'records_by_file': {},  # 改为按文件名统计
            'unique_files': set()
        }
        
        for record in records:
            # 按文件名统计
            filename = record.get('filename', 'unknown')
            stats['records_by_file'][filename] = stats['records_by_file'].get(filename, 0) + 1
            
            # 按快捷标签统计
            quick_tags = record.get('quick_tags', [])
            for tag in quick_tags:
                stats['records_by_quick_tags'][tag] = stats['records_by_quick_tags'].get(tag, 0) + 1
            
            # 按日期统计（只取日期部分）
            try:
                record_date = record['recorded_time'].split(' ')[0]  # 只取日期部分
                stats['records_by_date'][record_date] = stats['records_by_date'].get(record_date, 0) + 1
            except (KeyError, AttributeError):
                pass
            
            # 统计唯一文件
            filename = record.get('filename')
            if filename:
                stats['unique_files'].add(filename)
        
        stats['unique_files'] = len(stats['unique_files'])
        return stats
    
    def validate_record_content(self, content: str) -> Tuple[bool, str]:
        """验证记录内容"""
        if not content:
            return False, "Content cannot be empty"
        
        content = content.strip()
        if not content:
            return False, "Content cannot be empty after trimming whitespace"
        
        if len(content) > 10000:  # 限制内容长度
            return False, "Content is too long (maximum 10000 characters)"
        
        return True, "Valid content"
    
    def format_record_for_display(self, record: Dict) -> Dict:
        """格式化记录用于显示"""
        formatted = record.copy()
        
        def format_local_time(time_str: str) -> str:
            """将UTC时间转换为本地时间"""
            if not time_str:
                return 'Unknown'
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
            except (ValueError, TypeError):
                return time_str  # 返回原始字符串
        
        # 格式化时间（转换为本地时间）
        formatted['recorded_time_display'] = format_local_time(record.get('recorded_time', ''))
        formatted['modified_time_display'] = format_local_time(record.get('modified_time', ''))
        
        # 格式化标签
        quick_tags = record.get('quick_tags', [])
        formatted['quick_tags_display'] = ', '.join(quick_tags) if quick_tags else 'None'
        
        file_tags = record.get('file_tags', [])
        formatted['file_tags_display'] = ', '.join(file_tags) if file_tags else 'None'
        
        # 限制内容显示长度
        content = record.get('content', '')
        if len(content) > 100:
            formatted['content_preview'] = content[:97] + '...'
        else:
            formatted['content_preview'] = content
        
        return formatted
    
    def get_records_summary(self, records: List[Dict]) -> str:
        """获取记录摘要信息"""
        if not records:
            return "No records found"
        
        total_records = len(records)
        unique_files = len(set(record.get('filename', '') for record in records))
        
        # 统计标签使用情况
        tag_count = {}
        for record in records:
            for tag in record.get('quick_tags', []):
                tag_count[tag] = tag_count.get(tag, 0) + 1
        
        most_common_tags = sorted(tag_count.items(), key=lambda x: x[1], reverse=True)[:3]
        
        summary = f"Total Records: {total_records}, "
        summary += f"Files: {unique_files}"
        
        if most_common_tags:
            tag_summary = ', '.join([f"{tag}({count})" for tag, count in most_common_tags])
            summary += f", Most used tags: {tag_summary}"
        
        return summary
    
    def add_custom_quick_tag(self, tag: str):
        """添加自定义快捷标签"""
        if tag not in self.quick_tags:
            self.quick_tags.append(tag)
    
    def remove_custom_quick_tag(self, tag: str):
        """移除自定义快捷标签"""
        if tag in self.quick_tags:
            self.quick_tags.remove(tag)
