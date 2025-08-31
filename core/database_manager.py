"""
数据库管理模块
负责SQLite数据库的创建、连接和操作
"""
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class DatabaseManager:
    def __init__(self, experiment_folder: str):
        """初始化数据库管理器"""
        self.experiment_folder = experiment_folder
        self.db_path = os.path.join(experiment_folder, 'experiment_data.db')
        self.init_database()
    
    def init_database(self):
        """初始化数据库表结构"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 创建实验表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS experiments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    folder_path TEXT NOT NULL,
                    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    description TEXT
                )
            ''')
            
            # 创建实验组表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS experiment_groups (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_id INTEGER,
                    name TEXT NOT NULL,
                    folder_path TEXT NOT NULL,
                    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (experiment_id) REFERENCES experiments(id)
                )
            ''')
            
            # 创建数据文件表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS data_files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    group_id INTEGER,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    detected_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    tags_json TEXT,
                    FOREIGN KEY (group_id) REFERENCES experiment_groups(id)
                )
            ''')
            
            # 创建记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id INTEGER,
                    content TEXT NOT NULL,
                    quick_tags TEXT,
                    recorded_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    modified_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_id) REFERENCES data_files(id)
                )
            ''')
            
            conn.commit()
    
    def create_experiment(self, name: str, folder_path: str, description: str = "") -> int:
        """创建新实验记录"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO experiments (name, folder_path, description)
                VALUES (?, ?, ?)
            ''', (name, folder_path, description))
            conn.commit()
            return cursor.lastrowid
    
    def create_group(self, experiment_id: int, name: str, folder_path: str) -> int:
        """创建新实验组"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO experiment_groups (experiment_id, name, folder_path)
                VALUES (?, ?, ?)
            ''', (experiment_id, name, folder_path))
            conn.commit()
            return cursor.lastrowid
    
    def add_data_file(self, group_id: int, filename: str, file_path: str, 
                     tags: List[str] = None) -> int:
        """添加数据文件记录"""
        tags_json = json.dumps(tags if tags else [])
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO data_files (group_id, filename, file_path, tags_json)
                VALUES (?, ?, ?, ?)
            ''', (group_id, filename, file_path, tags_json))
            conn.commit()
            return cursor.lastrowid
    
    # 移除文件状态更新方法，不再需要
    
    def add_record(self, file_id: int, content: str, quick_tags: List[str] = None) -> int:
        """添加实验记录"""
        quick_tags_str = ','.join(quick_tags if quick_tags else [])
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO records (file_id, content, quick_tags)
                VALUES (?, ?, ?)
            ''', (file_id, content, quick_tags_str))
            conn.commit()
            return cursor.lastrowid
    
    def update_record(self, record_id: int, content: str, quick_tags: List[str] = None):
        """更新记录"""
        quick_tags_str = ','.join(quick_tags if quick_tags else [])
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE records 
                SET content = ?, quick_tags = ?, modified_time = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (content, quick_tags_str, record_id))
            conn.commit()
    
    def delete_record(self, record_id: int):
        """删除记录"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM records WHERE id = ?', (record_id,))
            conn.commit()
    
    def get_groups_by_experiment(self, experiment_id: int) -> List[Dict]:
        """获取实验的所有组"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, folder_path, created_time
                FROM experiment_groups
                WHERE experiment_id = ?
                ORDER BY created_time
            ''', (experiment_id,))
            rows = cursor.fetchall()
            return [{'id': row[0], 'name': row[1], 'folder_path': row[2], 'created_time': row[3]} 
                   for row in rows]
    
    def get_files_by_group(self, group_id: int) -> List[Dict]:
        """获取组的所有文件"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, filename, file_path, tags_json, detected_time
                FROM data_files
                WHERE group_id = ?
                ORDER BY detected_time
            ''', (group_id,))
            rows = cursor.fetchall()
            return [{'id': row[0], 'filename': row[1], 'file_path': row[2], 
                    'tags': json.loads(row[3]), 'detected_time': row[4]} 
                   for row in rows]
    
    def get_records_by_file(self, file_id: int) -> List[Dict]:
        """获取文件的所有记录"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, content, quick_tags, recorded_time, modified_time
                FROM records
                WHERE file_id = ?
                ORDER BY recorded_time DESC
            ''', (file_id,))
            rows = cursor.fetchall()
            return [{'id': row[0], 'content': row[1], 'quick_tags': row[2].split(',') if row[2] else [],
                    'recorded_time': row[3], 'modified_time': row[4]} for row in rows]
    
    def get_all_records_with_files(self, group_id: Optional[int] = None) -> List[Dict]:
        """获取所有记录及关联文件信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            query = '''
                SELECT r.id, r.content, r.quick_tags, r.recorded_time, r.modified_time,
                       df.filename, df.tags_json,
                       eg.name as group_name
                FROM records r
                JOIN data_files df ON r.file_id = df.id
                JOIN experiment_groups eg ON df.group_id = eg.id
            '''
            params = ()
            if group_id:
                query += ' WHERE df.group_id = ?'
                params = (group_id,)
            query += ' ORDER BY r.recorded_time ASC'  # 改为按时间顺序从前到后
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [{'id': row[0], 'content': row[1], 'quick_tags': row[2].split(',') if row[2] else [],
                    'recorded_time': row[3], 'modified_time': row[4], 'filename': row[5],
                    'file_tags': json.loads(row[6]), 'group_name': row[7]} 
                   for row in rows]
    
    def search_records(self, keyword: str, group_id: Optional[int] = None) -> List[Dict]:
        """搜索记录"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            query = '''
                SELECT r.id, r.content, r.quick_tags, r.recorded_time, r.modified_time,
                       df.filename, df.tags_json,
                       eg.name as group_name
                FROM records r
                JOIN data_files df ON r.file_id = df.id
                JOIN experiment_groups eg ON df.group_id = eg.id
                WHERE r.content LIKE ?
            '''
            params = (f'%{keyword}%',)
            if group_id:
                query += ' AND df.group_id = ?'
                params = (f'%{keyword}%', group_id)
            query += ' ORDER BY r.recorded_time ASC'  # 改为按时间顺序从前到后
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [{'id': row[0], 'content': row[1], 'quick_tags': row[2].split(',') if row[2] else [],
                    'recorded_time': row[3], 'modified_time': row[4], 'filename': row[5],
                    'file_tags': json.loads(row[6]), 'group_name': row[7]} 
                   for row in rows]
    
    def update_group_path(self, group_id: int, new_folder_path: str) -> bool:
        """更新组的文件夹路径"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE experiment_groups SET folder_path = ? WHERE id = ?
                ''', (new_folder_path, group_id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"更新组路径失败: {e}")
            return False
    
    def get_group_by_id(self, group_id: int) -> Optional[Dict]:
        """根据ID获取组信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, folder_path, created_time, experiment_id
                FROM experiment_groups
                WHERE id = ?
            ''', (group_id,))
            row = cursor.fetchone()
            if row:
                return {
                    'id': row[0], 
                    'name': row[1], 
                    'folder_path': row[2], 
                    'created_time': row[3],
                    'experiment_id': row[4]
                }
            return None
