"""
自定义GUI控件
包含快捷标签按钮、状态显示控件等
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QTextEdit, QGroupBox, QScrollArea,
                            QFrame, QTreeWidget, QTreeWidgetItem, QLineEdit,
                            QComboBox, QCheckBox, QHeaderView, QListWidget, 
                            QListWidgetItem, QAbstractItemView)
from PyQt5.QtCore import pyqtSignal, Qt, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
from typing import List, Dict, Optional


class QuickTagWidget(QWidget):
    """快捷标签选择控件"""
    
    tags_changed = pyqtSignal(list)  # 选中的标签发生变化
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # 新的快速标记选项
        self.quick_tags = ['Signals', 'Noise', 'Fluctuations', 'None']
        self.tag_buttons = {}
        self.selected_tag = None  # 只允许选择一个标签
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面"""
        layout = QVBoxLayout()
        
        # 创建Quick Tag组
        group_box = QGroupBox("Quick Tag")
        group_layout = QHBoxLayout()
        
        for tag in self.quick_tags:
            btn = QPushButton(tag)
            btn.setCheckable(True)
            btn.setProperty('class', 'quick-tag-button')
            btn.clicked.connect(lambda checked, t=tag: self._on_tag_clicked(t, checked))
            
            self.tag_buttons[tag] = btn
            group_layout.addWidget(btn)
        
        group_layout.addStretch()
        group_box.setLayout(group_layout)
        layout.addWidget(group_box)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def _on_tag_clicked(self, tag: str, checked: bool):
        """处理标签点击事件 - 单选模式"""
        if checked:
            # 取消其他按钮的选中状态
            for other_tag, button in self.tag_buttons.items():
                if other_tag != tag:
                    button.setChecked(False)
            self.selected_tag = tag
        else:
            self.selected_tag = None
        
        self.tags_changed.emit([self.selected_tag] if self.selected_tag else [])
    
    def get_selected_tags(self) -> List[str]:
        """获取选中的标签"""
        return [self.selected_tag] if self.selected_tag else []
    
    def set_selected_tags(self, tags: List[str]):
        """设置选中的标签"""
        # 只取第一个标签
        selected = tags[0] if tags else None
        
        for tag, button in self.tag_buttons.items():
            button.setChecked(tag == selected)
        
        self.selected_tag = selected
    
    def clear_selection(self):
        """清除所有选择"""
        self.selected_tag = None
        for button in self.tag_buttons.values():
            button.setChecked(False)
        self.tags_changed.emit([])


class StatusPanel(QWidget):
    """状态显示面板 - 紧凑布局"""
    
    # 信号定义
    experiment_path_change_requested = pyqtSignal()  # 请求修改实验路径
    group_selection_requested = pyqtSignal()         # 请求选择组
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.experiment_label = QLabel("No Experiment Selected")
        self.group_label = QLabel("No Group Selected")
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面 - 紧凑布局"""
        self.setProperty('class', 'status-panel')
        
        layout = QVBoxLayout()
        layout.setContentsMargins(6, 6, 6, 6)  # 减少内边距
        layout.setSpacing(4)  # 减小间距
        
        # 实验信息
        exp_layout = QHBoxLayout()
        exp_layout.setSpacing(4)  # 减小间距
        exp_title = QLabel("Exp:")
        exp_title.setProperty('class', 'status-label')
        exp_title.setMinimumWidth(35)  # 固定宽度
        self.experiment_label.setProperty('class', 'status-value')
        
        # 添加实验路径修改按钮
        exp_path_btn = QPushButton("⚙")
        exp_path_btn.setMaximumSize(32, 24)  # 调大按钮尺寸
        exp_path_btn.setToolTip("Change experiment path")
        exp_path_btn.clicked.connect(self.experiment_path_change_requested.emit)
        
        exp_layout.addWidget(exp_title)
        exp_layout.addWidget(self.experiment_label, 1)  # 使标签可伸缩
        exp_layout.addWidget(exp_path_btn)
        
        # 组信息
        group_layout = QHBoxLayout()
        group_layout.setSpacing(4)  # 减小间距
        group_title = QLabel("Group:")
        group_title.setProperty('class', 'status-label')
        group_title.setMinimumWidth(35)  # 固定宽度
        self.group_label.setProperty('class', 'status-value')
        
        # 添加组选择按钮
        group_path_btn = QPushButton("⚙")
        group_path_btn.setMaximumSize(32, 24)  # 调大按钮尺寸
        group_path_btn.setToolTip("Select or switch group")
        group_path_btn.clicked.connect(self.group_selection_requested.emit)
        
        group_layout.addWidget(group_title)
        group_layout.addWidget(self.group_label, 1)  # 使标签可伸缩
        group_layout.addWidget(group_path_btn)
        
        layout.addLayout(exp_layout)
        layout.addLayout(group_layout)
        
        self.setLayout(layout)
    
    def update_experiment(self, experiment_name: str):
        """更新实验名称"""
        self.experiment_label.setText(experiment_name)
    
    def update_group(self, group_name: str):
        """更新组名称"""
        self.group_label.setText(group_name)


class FileMonitorPanel(QWidget):
    """文件监控面板 - 紧凑布局"""
    
    # 信号定义
    select_file_requested = pyqtSignal()  # 请求选择文件
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file_label = QLabel("No file selected")
        self.tags_label = QLabel("No tags extracted")
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面 - 紧凑布局"""
        self.setProperty('class', 'file-monitor-panel')
        
        layout = QVBoxLayout()
        layout.setContentsMargins(6, 6, 6, 6)  # 减少内边距
        layout.setSpacing(4)  # 减小间距
        
        # 标题
        title = QLabel("File Monitor")
        title.setProperty('class', 'status-label')
        layout.addWidget(title)
        
        # 当前记录文件
        file_layout = QHBoxLayout()
        file_layout.setSpacing(4)  # 减小间距
        file_title = QLabel("Recording:")
        file_title.setMinimumWidth(65)  # 减小固定宽度
        self.current_file_label.setProperty('class', 'status-value')
        
        file_layout.addWidget(file_title)
        file_layout.addWidget(self.current_file_label, 1)  # 使标签可伸缩
        
        # 提取的标签
        tags_layout = QHBoxLayout()
        tags_layout.setSpacing(4)  # 减小间距
        tags_title = QLabel("Tags:")
        tags_title.setMinimumWidth(65)  # 减小固定宽度
        self.tags_label.setProperty('class', 'status-value')
        tags_layout.addWidget(tags_title)
        tags_layout.addWidget(self.tags_label, 1)  # 使标签可伸缩
        
        layout.addLayout(file_layout)
        layout.addLayout(tags_layout)
        
        self.setLayout(layout)
    
    def update_current_file(self, filename: str):
        """更新当前记录文件"""
        self.current_file_label.setText(filename if filename else "No file selected")
    
    def update_tags(self, tags: List[str]):
        """更新标签信息"""
        if not tags:
            self.tags_label.setText("No tags")
            self.tags_label.setToolTip("")
            return
        
        tags_text = ", ".join(tags)
        if len(tags_text) > 60:  # 减少显示长度以适应紧凑布局
            tags_text = tags_text[:57] + "..."
        
        self.tags_label.setText(tags_text)
        self.tags_label.setToolTip("\n".join(tags))


class FileListWidget(QWidget):
    """文件列表显示组件"""
    
    # 信号定义
    file_selected = pyqtSignal(str)  # 文件被选中
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.files_data = []
        self.selected_file = None  # 当前选中的文件
        self.recording_file = None  # 正在记录的文件
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面 - 紧凑布局"""
        self.setProperty('class', 'file-list-widget')
        
        layout = QVBoxLayout()
        layout.setContentsMargins(6, 6, 6, 6)  # 减少内边距
        layout.setSpacing(4)  # 减小间距
        
        # 标题
        title = QLabel("Current Files")
        title.setProperty('class', 'status-label')
        layout.addWidget(title)
        
        # 文件列表
        self.file_list = QListWidget()
        self.file_list.setMinimumHeight(150)  # 减少高度以节省空间
        self.file_list.itemClicked.connect(self._on_file_clicked)
        layout.addWidget(self.file_list)
        
        self.setLayout(layout)
    
    def _on_file_clicked(self, item):
        """处理文件点击事件"""
        filename = item.text().split(' -')[0].strip()  # 去除大小部分
        self.selected_file = filename
        
        # 高亮显示选中的文件
        for i in range(self.file_list.count()):
            list_item = self.file_list.item(i)
            current_filename = list_item.text().split(' -')[0].strip()
            if current_filename == filename:
                list_item.setSelected(True)
                list_item.setBackground(QColor(200, 220, 255))  # 浅蓝色背景
            else:
                list_item.setSelected(False)
                list_item.setBackground(QColor(255, 255, 255))  # 白色背景
        
        self.file_selected.emit(filename)
    
    def set_selected_file(self, filename: str):
        """设置选中的文件"""
        self.selected_file = filename
        self._update_file_highlighting()
    
    def set_recording_file(self, filename: str):
        """设置正在记录的文件，需要持续高亮"""
        self.recording_file = filename
        self._update_file_highlighting()
    
    def _update_file_highlighting(self):
        """更新文件高亮显示"""
        for i in range(self.file_list.count()):
            item = self.file_list.item(i)
            current_filename = item.text().split(' -')[0].strip()
            
            if current_filename == self.recording_file:
                # 正在记录的文件使用绿色高亮
                item.setBackground(QColor(200, 255, 200))  # 浅绿色背景
                item.setSelected(True)
            elif current_filename == self.selected_file:
                # 选中的文件使用蓝色高亮
                item.setBackground(QColor(200, 220, 255))  # 浅蓝色背景
                item.setSelected(True)
            else:
                item.setSelected(False)
                item.setBackground(QColor(255, 255, 255))  # 白色背景
    
    def update_files(self, files_info: Dict[str, Dict]):
        """更新文件列表"""
        self.file_list.clear()
        
        if not files_info:
            item = QListWidgetItem("No files detected")
            item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
            self.file_list.addItem(item)
            return
        
        # 按文件名排序
        sorted_files = sorted(files_info.items(), key=lambda x: x[0])
        
        for file_path, info in sorted_files:
            import os
            filename = os.path.basename(file_path)
            
            # 获取文件大小
            try:
                file_size = os.path.getsize(file_path)
                if file_size >= 1024 * 1024:  # MB
                    size_str = f"{file_size / (1024 * 1024):.1f} MB"
                elif file_size >= 1024:  # KB
                    size_str = f"{file_size / 1024:.1f} KB"
                else:  # Bytes
                    size_str = f"{file_size} B"
            except OSError:
                size_str = "Unknown"
            
            item_text = f"{filename} - {size_str}"
            item = QListWidgetItem(item_text)
            
            item.setForeground(QColor(68, 68, 68))  # 深灰色
            
            self.file_list.addItem(item)
        
        # 更新高亮显示
        self._update_file_highlighting()


class RecordsTable(QTreeWidget):
    """记录表格控件 - 使用树形结构显示Group -> 文件 -> 记录的层级结构"""
    
    record_selected = pyqtSignal(int)  # 记录被选中
    record_double_clicked = pyqtSignal(int)  # 记录被双击
    records_multi_selected = pyqtSignal(list)  # 多个记录被选中
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.records_data = []
        # 保存用户的展开/折叠状态
        self.expanded_groups = set()  # 保存展开的Group名称
        self.expanded_files = set()   # 保存展开的文件路径 (group_name/filename)
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面"""
        # 设置列
        columns = ['File / Record', 'Time', 'Quick Tags', 'Content']
        self.setColumnCount(len(columns))
        self.setHeaderLabels(columns)
        
        # 设置树形控件属性
        self.setAlternatingRowColors(True)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)  # 支持多选
        self.setRootIsDecorated(True)
        self.setItemsExpandable(True)
        
        # 设置列宽
        header = self.header()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # File/Record
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Time
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Tags
        header.setSectionResizeMode(3, QHeaderView.Stretch)           # Content
        
        # 连接信号
        self.itemSelectionChanged.connect(self._on_selection_changed)
        self.itemDoubleClicked.connect(self._on_double_clicked)
        # 连接展开/折叠信号来保存用户状态
        self.itemExpanded.connect(self._on_item_expanded)
        self.itemCollapsed.connect(self._on_item_collapsed)
    
    def update_records(self, records: List[Dict]):
        """更新记录数据 - 按Group -> 文件分组显示"""
        self.records_data = records
        self.clear()
        
        if not records:
            return
        
        # 先按Group分组
        group_dict = {}
        for record in records:
            group_name = record.get('group_name', 'Unknown Group')
            if group_name not in group_dict:
                group_dict[group_name] = []
            group_dict[group_name].append(record)
        
        # 按Group名排序
        for group_name in sorted(group_dict.keys()):
            group_records = group_dict[group_name]
            
            # 创建Group父节点
            group_item = QTreeWidgetItem(self)
            group_item.setText(0, f"📁 {group_name}")
            
            # Group创建时间（取第一个记录的时间）
            if group_records:
                first_record = group_records[0]
                create_time = first_record.get('recorded_time', '')
                group_item.setText(1, create_time.split(' ')[0] if create_time else '')  # 只显示日期
            
            group_item.setText(2, '')  # Group节点不显示标签
            group_item.setText(3, f"{len(group_records)} total records")  # 显示总记录数
            
            # 设置Group节点样式（深一些的背景色）
            group_item.setBackground(0, QColor(220, 220, 220))
            group_item.setBackground(1, QColor(220, 220, 220))
            group_item.setBackground(2, QColor(220, 220, 220))
            group_item.setBackground(3, QColor(220, 220, 220))
            
            # 为Group节点设置标识
            group_item.setData(0, Qt.UserRole, None)  # Group节点没有record_id
            
            # 在Group下按文件分组
            file_groups = {}
            for record in group_records:
                filename = record.get('filename', 'Unknown')
                if filename not in file_groups:
                    file_groups[filename] = []
                file_groups[filename].append(record)
            
            # 按文件名排序
            for filename in sorted(file_groups.keys()):
                file_records = file_groups[filename]
                
                # 创建文件节点（作Group的子节点）
                file_item = QTreeWidgetItem(group_item)
                file_item.setText(0, f"  📄 {filename}")
                
                # 文件创建时间
                if file_records:
                    first_record = file_records[0]
                    create_time = first_record.get('file_created_time', '') or first_record.get('recorded_time', '')
                    file_item.setText(1, create_time.split(' ')[0] if create_time else '')
                
                file_item.setText(2, '')  # 文件节点不显示标签
                file_item.setText(3, f"{len(file_records)} records")  # 显示记录数量
                
                # 设置文件节点样式
                file_item.setBackground(0, QColor(240, 240, 240))
                file_item.setBackground(1, QColor(240, 240, 240))
                file_item.setBackground(2, QColor(240, 240, 240))
                file_item.setBackground(3, QColor(240, 240, 240))
                
                # 为文件节点设置标识
                file_item.setData(0, Qt.UserRole, None)  # 文件节点没有record_id
                
                # 按时间排序记录
                sorted_records = sorted(file_records, 
                                      key=lambda x: x.get('recorded_time', ''),
                                      reverse=False)  # 按时间正序
                
                # 为每个记录创建子节点
                for record in sorted_records:
                    record_item = QTreeWidgetItem(file_item)
                    
                    # 记录编号和部分内容（前30字符）
                    content_preview = record.get('content', '')[:30] + ('...' if len(record.get('content', '')) > 30 else '')
                    record_item.setText(0, f"    • {content_preview}")
                    
                    # 时间
                    record_item.setText(1, record.get('recorded_time_display', ''))
                    
                    # 快捷标签
                    record_item.setText(2, record.get('quick_tags_display', ''))
                    
                    # 完整内容
                    content = record.get('content', '')
                    record_item.setText(3, content)
                    record_item.setToolTip(3, content)  # 鼠标悬停显示完整内容
                    
                    # 存储record_id
                    record_item.setData(0, Qt.UserRole, record['id'])
        
        # 根据保存的状态恢复展开/折叠
        self._restore_expansion_state()
    
    def _on_selection_changed(self):
        """处理选择变化"""
        selected_items = self.selectedItems()
        selected_record_ids = []
        
        for item in selected_items:
            record_id = item.data(0, Qt.UserRole)
            if record_id:  # 只有记录节点才有record_id
                selected_record_ids.append(record_id)
        
        # 发射多选信号
        if selected_record_ids:
            self.records_multi_selected.emit(selected_record_ids)
            # 保持单选兼容性，使用第一个选中的记录
            self.record_selected.emit(selected_record_ids[0])
    
    def _on_double_clicked(self, item, column):
        """处理双击事件"""
        record_id = item.data(0, Qt.UserRole)
        if record_id:  # 只有记录节点才能编辑
            self.record_double_clicked.emit(record_id)
        else:
            # Group或文件节点，切换展开/折叠状态
            if item.isExpanded():
                item.setExpanded(False)
            else:
                item.setExpanded(True)
    
    def get_selected_record_id(self) -> Optional[int]:
        """获取选中的记录ID"""
        current_item = self.currentItem()
        if current_item:
            return current_item.data(0, Qt.UserRole)
        return None
    
    def get_selected_record_ids(self) -> List[int]:
        """获取所有选中的记录ID列表"""
        selected_items = self.selectedItems()
        record_ids = []
        
        for item in selected_items:
            record_id = item.data(0, Qt.UserRole)
            if record_id:  # 只有记录节点才有record_id
                record_ids.append(record_id)
        
        return record_ids
    
    def _on_item_expanded(self, item):
        """处理节点展开事件，保存用户操作"""
        text = item.text(0)
        if text.startswith('📁'):  # Group节点
            group_name = text[2:].strip()  # 移除图标和空格
            self.expanded_groups.add(group_name)
        elif text.startswith('  📄'):  # 文件节点
            # 获取父节点（Group）名称
            parent_item = item.parent()
            if parent_item:
                group_name = parent_item.text(0)[2:].strip()
                filename = text[4:].strip()  # 移除缩进和图标
                file_key = f"{group_name}/{filename}"
                self.expanded_files.add(file_key)
    
    def _on_item_collapsed(self, item):
        """处理节点折叠事件，保存用户操作"""
        text = item.text(0)
        if text.startswith('📁'):  # Group节点
            group_name = text[2:].strip()
            self.expanded_groups.discard(group_name)  # 从展开集合中移除
        elif text.startswith('  📄'):  # 文件节点
            parent_item = item.parent()
            if parent_item:
                group_name = parent_item.text(0)[2:].strip()
                filename = text[4:].strip()
                file_key = f"{group_name}/{filename}"
                self.expanded_files.discard(file_key)
    
    def _restore_expansion_state(self):
        """恢复保存的展开/折叠状态"""
        # 如果是第一次加载，默认展开所有Group节点但不展开文件节点
        if not self.expanded_groups and not self.expanded_files:
            # 第一次加载，只展开Group节点
            for i in range(self.topLevelItemCount()):
                group_item = self.topLevelItem(i)
                group_item.setExpanded(True)
                group_name = group_item.text(0)[2:].strip()
                self.expanded_groups.add(group_name)
            return
        
        # 恢复保存的展开状态
        for i in range(self.topLevelItemCount()):
            group_item = self.topLevelItem(i)
            group_name = group_item.text(0)[2:].strip()
            
            # 设置Group节点的展开状态
            if group_name in self.expanded_groups:
                group_item.setExpanded(True)
            else:
                group_item.setExpanded(False)
            
            # 设置文件节点的展开状态
            for j in range(group_item.childCount()):
                file_item = group_item.child(j)
                filename = file_item.text(0)[4:].strip()
                file_key = f"{group_name}/{filename}"
                
                if file_key in self.expanded_files:
                    file_item.setExpanded(True)
                else:
                    file_item.setExpanded(False)


class SearchFilterWidget(QWidget):
    """搜索和筛选控件"""
    
    search_requested = pyqtSignal(str)  # 搜索请求
    filter_changed = pyqtSignal(dict)   # 筛选条件变化
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面"""
        layout = QHBoxLayout()
        
        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search records...")
        self.search_input.textChanged.connect(self._on_search_text_changed)
        
        # 移除文件状态筛选，不再支持
        
        # 快捷标签筛选
        tag_label = QLabel("Quick Tags:")
        self.tag_combo = QComboBox()
        self.tag_combo.addItem('All Tags')
        self.tag_combo.currentTextChanged.connect(self._on_filter_changed)
        
        layout.addWidget(QLabel("Search:"))
        layout.addWidget(self.search_input)
        layout.addWidget(tag_label)
        layout.addWidget(self.tag_combo)
        layout.addStretch()
        
        self.setLayout(layout)
        
        # 延迟搜索定时器
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self._emit_search)
        
    def _on_search_text_changed(self):
        """搜索文本变化时的处理"""
        self.search_timer.stop()
        self.search_timer.start(500)  # 延迟500ms搜索
    
    def _emit_search(self):
        """发出搜索信号"""
        search_text = self.search_input.text().strip()
        self.search_requested.emit(search_text)
    
    def _on_filter_changed(self):
        """筛选条件变化"""
        filters = {
            'tag': self.tag_combo.currentText() if self.tag_combo.currentText() != 'All Tags' else None
        }
        self.filter_changed.emit(filters)
    
    def update_tag_options(self, tags: List[str]):
        """更新标签选项"""
        current_tag = self.tag_combo.currentText()
        self.tag_combo.clear()
        self.tag_combo.addItem('All Tags')
        self.tag_combo.addItems(tags)
        
        # 恢复之前的选择
        index = self.tag_combo.findText(current_tag)
        if index >= 0:
            self.tag_combo.setCurrentIndex(index)
    
    def clear_search(self):
        """清除搜索"""
        self.search_input.clear()
        self.tag_combo.setCurrentIndex(0)
