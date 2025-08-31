"""
主窗口模块
实现应用程序的主界面和交互逻辑
"""
import os
from datetime import datetime
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QSplitter, QToolBar, QAction, QTextEdit, QPushButton,
                            QLabel, QMessageBox, QFileDialog, QInputDialog,
                            QStatusBar, QProgressBar)
from PyQt5.QtCore import Qt, QTimer, pyqtSlot
from PyQt5.QtGui import QFont, QIcon

from .widgets import (QuickTagWidget, StatusPanel, FileMonitorPanel, 
                     RecordsTable, SearchFilterWidget, FileListWidget)
from .styles import get_app_stylesheet, get_button_style
from core import ExperimentManager, RecordManager


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.experiment_manager = ExperimentManager()
        self.record_manager = None
        self.current_file_id = None
        
        # UI组件
        self.status_panel = None
        self.file_monitor_panel = None
        self.file_list_widget = None
        self.quick_tag_widget = None
        self.observation_text = None
        self.save_button = None
        self.records_table = None
        self.search_filter_widget = None
        
        self.setup_ui()
        self.setup_connections()
        self.setup_statusbar()
        
        # 定时刷新
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_file_monitor_display)
        self.refresh_timer.start(2000)  # 每2秒刷新一次
        
        # 定时保存状态
        self.state_save_timer = QTimer()
        self.state_save_timer.timeout.connect(self._save_app_state)
        self.state_save_timer.start(30000)  # 每30秒保存一次状态
        
        # 设置窗口属性
        self.setWindowTitle("Experiment Data Logger")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # 加载之前的应用状态
        QTimer.singleShot(1000, self._load_app_state)  # 延迟加载以确保界面初始化完成
    
    def setup_ui(self):
        """设置用户界面"""
        # 应用样式表
        self.setStyleSheet(get_app_stylesheet())
        
        # 创建中央控件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建主分割器
        main_splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(main_splitter)
        
        # 左侧面板
        left_panel = self.create_left_panel()
        main_splitter.addWidget(left_panel)
        
        # 右侧面板 
        right_panel = self.create_right_panel()
        main_splitter.addWidget(right_panel)
        
        # 设置分割器比例
        main_splitter.setSizes([800, 600])
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # 选择实验文件夹
        select_folder_action = QAction("Select Experiment Folder", self)
        select_folder_action.triggered.connect(self.select_experiment_folder)
        toolbar.addAction(select_folder_action)
        
        # 添加调试按钮
        debug_action = QAction("Debug Info", self)
        debug_action.triggered.connect(self.show_debug_info)
        toolbar.addAction(debug_action)
        
        toolbar.addSeparator()
        
        # 新建实验组
        new_group_action = QAction("New Group", self)
        new_group_action.triggered.connect(self.create_new_group)
        toolbar.addAction(new_group_action)
        
        toolbar.addSeparator()
        
        # 导出记录
        export_action = QAction("Export Records", self)
        export_action.triggered.connect(self.export_records)
        toolbar.addAction(export_action)
        
        # 设置
        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self.show_settings)
        toolbar.addAction(settings_action)
    
    def create_left_panel(self) -> QWidget:
        """创建左侧面板"""
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_widget.setLayout(left_layout)
        
        # 状态面板
        self.status_panel = StatusPanel()
        left_layout.addWidget(self.status_panel)
        
        # 文件监控面板
        self.file_monitor_panel = FileMonitorPanel()
        left_layout.addWidget(self.file_monitor_panel)
        
        # 文件列表显示
        self.file_list_widget = FileListWidget()
        left_layout.addWidget(self.file_list_widget)
        
        # 记录输入面板
        record_input_panel = self.create_record_input_panel()
        left_layout.addWidget(record_input_panel)
        
        return left_widget
    
    def create_record_input_panel(self) -> QWidget:
        """创建记录输入面板"""
        panel = QWidget()
        panel.setProperty('class', 'record-input-panel')
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # 标题
        title = QLabel("Record Observations")
        title.setProperty('class', 'status-label')
        layout.addWidget(title)
        
        # 观察记录文本框
        self.observation_text = QTextEdit()
        self.observation_text.setPlaceholderText("Enter your experimental observations here...")
        self.observation_text.setMinimumHeight(150)
        layout.addWidget(self.observation_text)
        
        # 快捷标签
        self.quick_tag_widget = QuickTagWidget()
        layout.addWidget(self.quick_tag_widget)
        
        # 保存按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.save_button = QPushButton("Save Record")
        self.save_button.setProperty('class', 'save-button')
        self.save_button.clicked.connect(self.save_record)
        button_layout.addWidget(self.save_button)
        
        layout.addLayout(button_layout)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """创建右侧面板"""
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_widget.setLayout(right_layout)
        
        # 记录历史面板标题
        title = QLabel("Records History")
        title.setProperty('class', 'status-label')
        right_layout.addWidget(title)
        
        # 搜索和筛选
        self.search_filter_widget = SearchFilterWidget()
        right_layout.addWidget(self.search_filter_widget)
        
        # 记录表格
        self.records_table = RecordsTable()
        right_layout.addWidget(self.records_table)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        # 记录操作
        edit_button = QPushButton("Edit")
        edit_button.clicked.connect(self.edit_selected_record)
        button_layout.addWidget(edit_button)
        
        # 智能删除按钮 - 根据选择数量自动处理单个或批量删除
        self.delete_button = QPushButton("Delete")
        self.delete_button.setStyleSheet(get_button_style("danger"))
        self.delete_button.clicked.connect(self.smart_delete_records)
        button_layout.addWidget(self.delete_button)
        
        # 批量导出按钮
        batch_export_button = QPushButton("Export Selected")
        batch_export_button.clicked.connect(self.batch_export_records)
        button_layout.addWidget(batch_export_button)
        
        button_layout.addStretch()
        
        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_records)
        button_layout.addWidget(refresh_button)
        
        # 添加刷新文件监控按钮
        refresh_monitor_button = QPushButton("Refresh Monitor")
        refresh_monitor_button.clicked.connect(self.refresh_file_monitor)
        button_layout.addWidget(refresh_monitor_button)
        
        right_layout.addLayout(button_layout)
        
        return right_widget
    
    def setup_connections(self):
        """设置信号连接"""
        # 文件监控连接
        file_monitor = self.experiment_manager.get_file_monitor()
        file_monitor.file_detected.connect(self.on_file_detected)
        file_monitor.file_status_changed.connect(self.on_file_status_changed)
        
        # 状态面板连接
        if self.status_panel:
            self.status_panel.experiment_path_change_requested.connect(self.change_experiment_path)
            self.status_panel.group_selection_requested.connect(self.change_group_path)
        
        # 文件监控面板连接 - 移除select_file_requested信号连接
        pass
        
        # 文件列表连接
        if self.file_list_widget:
            self.file_list_widget.file_selected.connect(self.select_file_for_recording)
        
        # 记录表格连接
        if self.records_table:
            self.records_table.record_selected.connect(self.on_record_selected)
            self.records_table.record_double_clicked.connect(self.edit_record_by_id)
            self.records_table.records_multi_selected.connect(self.on_records_multi_selected)  # 多选连接
        
        # 搜索筛选连接
        if self.search_filter_widget:
            self.search_filter_widget.search_requested.connect(self.search_records)
            self.search_filter_widget.filter_changed.connect(self.apply_filters)
        
        # 快捷标签连接
        if self.quick_tag_widget:
            self.quick_tag_widget.tags_changed.connect(self.on_quick_tags_changed)
    
    def setup_statusbar(self):
        """设置状态栏"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.statusbar.addPermanentWidget(self.progress_bar)
        
        # 状态信息
        self.statusbar.showMessage("Ready")
    
    @pyqtSlot()
    def select_experiment_folder(self):
        """选择实验文件夹"""
        folder = QFileDialog.getExistingDirectory(
            self, "Select Experiment Folder", 
            os.path.expanduser("~")
        )
        
        if folder:
            success = self.experiment_manager.set_experiment_folder(folder)
            if success:
                experiment_name = os.path.basename(folder)
                self.status_panel.update_experiment(experiment_name)
                
                # 创建记录管理器
                self.record_manager = RecordManager(self.experiment_manager.database_manager)
                
                self.statusbar.showMessage(f"Loaded experiment: {experiment_name}")
                
                # 检查是否有现有的组
                groups = self.experiment_manager.get_groups()
                if not groups:
                    # 扫描现有的文件夹并导入为组
                    imported_groups = self.experiment_manager.scan_and_import_existing_groups()
                    if imported_groups:
                        self.statusbar.showMessage(f"Imported {len(imported_groups)} existing groups: {', '.join(imported_groups)}")
                    groups = self.experiment_manager.get_groups()
                
                if groups:
                    # 自动切换到最新的组
                    latest_group = groups[-1]
                    self.experiment_manager.switch_to_group(latest_group['id'])
                    self.status_panel.update_group(latest_group['name'])
                    
                    # 启动文件监控后稍等然后刷新
                    QTimer.singleShot(2000, self.refresh_file_monitor)
                
                self.refresh_records()
            else:
                QMessageBox.warning(self, "Error", "Failed to load experiment folder")
    
    @pyqtSlot()
    def create_new_group(self):
        """创建新的实验组"""
        if not self.experiment_manager.get_experiment_folder():
            QMessageBox.warning(self, "Warning", "Please select an experiment folder first")
            return
        
        group_name, ok = QInputDialog.getText(
            self, "New Group", "Enter group name (leave empty for auto-generation):"
        )
        
        if ok:
            success, result = self.experiment_manager.create_new_group(
                group_name.strip() if group_name.strip() else None
            )
            
            if success:
                self.status_panel.update_group(result)
                
                # 创建组后稍等然后刷新文件监控
                QTimer.singleShot(2000, self.refresh_file_monitor)
                
                self.statusbar.showMessage(f"Created new group: {result}")
                self.refresh_records()
            else:
                QMessageBox.warning(self, "Error", f"Failed to create group: {result}")
    
    @pyqtSlot()
    def change_experiment_path(self):
        """修改实验路径"""
        current_folder = self.experiment_manager.get_experiment_folder()
        new_folder = QFileDialog.getExistingDirectory(
            self, "Select New Experiment Folder", 
            current_folder if current_folder else os.path.expanduser("~")
        )
        
        if new_folder and new_folder != current_folder:
            success = self.experiment_manager.set_experiment_folder(new_folder)
            if success:
                experiment_name = os.path.basename(new_folder)
                self.status_panel.update_experiment(experiment_name)
                self.statusbar.showMessage(f"Changed experiment path to: {experiment_name}")
                self.refresh_records()
            else:
                QMessageBox.warning(self, "Error", "Failed to change experiment folder")
    
    @pyqtSlot()
    def change_group_path(self):
        """选择或切换组"""
        if not self.experiment_manager.get_experiment_folder():
            QMessageBox.warning(self, "Warning", "Please select an experiment folder first.")
            return
        
        # 获取所有可用的组文件夹
        available_folders = self.experiment_manager.get_available_group_folders()
        
        if not available_folders:
            QMessageBox.information(self, "Info", "No folders found in the experiment directory. You can create a new group using the toolbar.")
            return
        
        # 创建选择对话框
        folder_names = []
        for folder in available_folders:
            if folder['is_existing_group']:
                folder_names.append(f"{folder['name']} (existing group)")
            else:
                folder_names.append(f"{folder['name']} (new folder)")
        
        selected_name, ok = QInputDialog.getItem(
            self, "Select Group", "Choose a group to switch to:", folder_names, 0, False
        )
        
        if ok and selected_name:
            # 找到对应的文件夹
            folder_name = selected_name.split(' (')[0]
            selected_folder = next((f for f in available_folders if f['name'] == folder_name), None)
            
            if selected_folder:
                if selected_folder['is_existing_group']:
                    # 切换到现有组
                    success = self.experiment_manager.switch_to_group(selected_folder['group_id'])
                    if success:
                        self.status_panel.update_group(selected_folder['name'])
                        self.statusbar.showMessage(f"Switched to group: {selected_folder['name']}")
                        # 刷新文件监控
                        QTimer.singleShot(1000, self.refresh_file_monitor)
                        # 确保record_manager存在
                        if not self.record_manager:
                            from core import RecordManager
                            self.record_manager = RecordManager(self.experiment_manager.database_manager)
                    else:
                        QMessageBox.warning(self, "Error", "Failed to switch to group")
                else:
                    # 创建新组
                    if selected_folder:
                        group_id = self.experiment_manager.database_manager.create_group(
                            self.experiment_manager.current_experiment_id, 
                            selected_folder['name'], 
                            selected_folder['path']
                        )
                        
                        if group_id:
                            success = self.experiment_manager.switch_to_group(group_id)
                            if success:
                                self.status_panel.update_group(selected_folder['name'])
                                self.statusbar.showMessage(f"Created and switched to new group: {selected_folder['name']}")
                                # 刷新文件监控
                                QTimer.singleShot(1000, self.refresh_file_monitor)
                                # 确保record_manager存在
                                if not self.record_manager:
                                    from core import RecordManager
                                    self.record_manager = RecordManager(self.experiment_manager.database_manager)
                            else:
                                QMessageBox.warning(self, "Error", "Failed to switch to new group")
                        else:
                            QMessageBox.warning(self, "Error", "Failed to create new group")
    
    # 移除show_file_selection_dialog方法，不再需要
    
    @pyqtSlot(str)
    def select_file_for_recording(self, filename: str):
        """选择文件用于记录"""
        files = self.experiment_manager.get_current_group_files()
        selected_file = next((f for f in files if f['filename'] == filename), None)
        
        if selected_file:
            self.current_file_id = selected_file['id']
            self.file_monitor_panel.update_current_file(filename)
            
            # 更新文件标签信息
            file_tags = selected_file.get('tags', [])
            if file_tags:
                self.file_monitor_panel.update_tags(file_tags)
            else:
                # 如果数据库中没有标签，尝试从文件监控器获取
                file_monitor = self.experiment_manager.get_file_monitor()
                monitored_files = file_monitor.get_monitored_files()
                for file_path, info in monitored_files.items():
                    if os.path.basename(file_path) == filename:
                        self.file_monitor_panel.update_tags(info.get('tags', []))
                        break
            
            # 更新文件列表高亮 - 设置为录制文件
            if self.file_list_widget:
                self.file_list_widget.set_recording_file(filename)
                self.file_list_widget.set_selected_file(filename)
            
            self.statusbar.showMessage(f"Selected file for recording: {filename}")
        else:
            QMessageBox.warning(self, "Warning", f"File not found: {filename}")
    
    def get_target_file_for_observation(self):
        """获取观察记录的目标文件"""
        # 如果有正在记录的文件，优先使用
        if self.current_file_id:
            return self.current_file_id
        
        # 如果没有，查找最近记录的文件
        files = self.experiment_manager.get_current_group_files()
        if not files:
            return None
        
        # 按修改时间排序，选择最近的文件
        sorted_files = sorted(files, key=lambda x: x.get('detected_time', ''), reverse=True)
        if sorted_files:
            recent_file = sorted_files[0]
            self.current_file_id = recent_file['id']
            self.file_monitor_panel.update_current_file(recent_file['filename'])
            
            # 更新文件列表高亮
            if self.file_list_widget:
                self.file_list_widget.set_selected_file(recent_file['filename'])
            
            return recent_file['id']
        
        return None
    
    @pyqtSlot()
    def refresh_file_monitor(self):
        """刷新文件监控"""
        file_monitor = self.experiment_manager.get_file_monitor()
        file_monitor.refresh_monitoring()
        self.statusbar.showMessage("File monitor refreshed")
        
        # 稍后更新显示
        QTimer.singleShot(1000, self.refresh_file_monitor_display)
    
    @pyqtSlot()
    def save_record(self):
        """保存记录"""
        content = self.observation_text.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "Warning", "Please enter observation content")
            return
        
        # 确保 record_manager 存在
        if not self.record_manager:
            if self.experiment_manager.database_manager:
                from core import RecordManager
                self.record_manager = RecordManager(self.experiment_manager.database_manager)
            else:
                QMessageBox.warning(self, "Warning", "No experiment loaded. Please select an experiment folder first.")
                return
        
        # 获取目标文件 - 确保使用当前选中的recording file
        target_file_id = self.get_target_file_for_observation()
        if not target_file_id:
            QMessageBox.warning(self, "Warning", "No files available for recording. Please ensure files exist in the current group.")
            return
        
        # 验证文件关联的正确性
        files = self.experiment_manager.get_current_group_files()
        target_file = next((f for f in files if f['id'] == target_file_id), None)
        if target_file:
            current_recording_file = self.file_list_widget.recording_file if self.file_list_widget else None
            if current_recording_file and target_file['filename'] != current_recording_file:
                # 文件关联不一致，使用当前recording file
                correct_file = next((f for f in files if f['filename'] == current_recording_file), None)
                if correct_file:
                    target_file_id = correct_file['id']
                    self.current_file_id = correct_file['id']
        
        quick_tags = self.quick_tag_widget.get_selected_tags()
        
        try:
            record_id = self.record_manager.add_record(target_file_id, content, quick_tags)
            if record_id:
                # 保存成功后保存应用状态
                self._save_app_state()
                
                self.observation_text.clear()
                self.quick_tag_widget.clear_selection()
                self.refresh_records()
                self.statusbar.showMessage("Record saved successfully")
            else:
                QMessageBox.warning(self, "Error", "Failed to save record")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save record: {str(e)}")
    
    @pyqtSlot()
    def export_records(self):
        """导出记录 - 导出整个实验的所有记录"""
        if not self.experiment_manager.get_experiment_folder():
            QMessageBox.warning(self, "Warning", "No experiment loaded")
            return
        
        # 使用实验名称作为默认文件名
        experiment_name = os.path.basename(self.experiment_manager.get_experiment_folder())
        default_filename = f"{experiment_name}_all_records.xlsx"
        default_path = os.path.join(os.path.expanduser("~"), default_filename)
        
        file_path, file_filter = QFileDialog.getSaveFileName(
            self, "Export All Records",
            default_path,
            "Excel Files (*.xlsx);;Text Files (*.txt)"
        )
        
        if file_path:
            format_type = 'excel' if file_path.endswith('.xlsx') else 'txt'
            # 传入None来导出所有组的记录，而不是只导出当前组
            success = self.experiment_manager.export_records(
                file_path, format_type, None  # None 表示导出所有记录
            )
            
            if success:
                QMessageBox.information(self, "Success", f"All records exported to {file_path}")
            else:
                QMessageBox.warning(self, "Error", "Failed to export records")
    
    @pyqtSlot()
    def show_settings(self):
        """显示设置对话框"""
        QMessageBox.information(self, "Settings", "Settings dialog not implemented yet")
    
    @pyqtSlot()
    def refresh_records(self):
        """刷新记录列表 - 显示整个实验的所有记录"""
        if not self.record_manager:
            if self.experiment_manager.database_manager:
                from core import RecordManager
                self.record_manager = RecordManager(self.experiment_manager.database_manager)
            else:
                return
        
        try:
            # 修改：获取整个实验的所有记录，而不仅仅是当前组
            records = self.record_manager.get_records_by_group(None)  # None 表示获取所有记录
            
            # 格式化记录用于显示
            formatted_records = [self.record_manager.format_record_for_display(r) for r in records]
            
            self.records_table.update_records(formatted_records)
            
            # 更新搜索筛选选项
            all_tags = set()
            for record in records:
                all_tags.update(record.get('quick_tags', []))
            
            self.search_filter_widget.update_tag_options(list(all_tags))
            
            # 更新状态栏
            current_group_name = "All Groups"
            if self.experiment_manager.get_current_group_id():
                group_info = self.experiment_manager.get_current_group_info()
                if group_info:
                    current_group_name = group_info.get('name', 'Unknown')
            
            self.statusbar.showMessage(f"Loaded {len(records)} records from all groups (Current: {current_group_name})")
            
        except Exception as e:
            self.statusbar.showMessage(f"Error loading records: {str(e)}")
    
    @pyqtSlot(str, str, list)
    def on_file_detected(self, file_path: str, status: str, tags: list):
        """处理文件检测事件"""
        self.experiment_manager.on_file_detected(file_path, status, tags)
        
        # 立即更新文件列表并自动选择新文件
        QTimer.singleShot(100, self._auto_select_new_file)  # 稍微延迟以确保数据库更新完成
        
        filename = os.path.basename(file_path)
        self.statusbar.showMessage(f"New file detected: {filename}")
        
        # 更新文件监控面板的标签显示
        if tags:
            self.file_monitor_panel.update_tags(tags)
    
    def _auto_select_new_file(self):
        """自动选择最新的文件"""
        files = self.experiment_manager.get_current_group_files()
        if files:
            # 按检测时间排序，选择最新的文件
            latest_file = max(files, key=lambda x: x.get('detected_time', ''))
            
            self.current_file_id = latest_file['id']
            filename = latest_file['filename']
            
            # 更新文件监控面板显示
            self.file_monitor_panel.update_current_file(filename)
            
            # 更新文件标签信息
            file_tags = latest_file.get('tags', [])
            if file_tags:
                self.file_monitor_panel.update_tags(file_tags)
            
            # 更新文件列表高亮 - 设置为录制文件
            if self.file_list_widget:
                self.file_list_widget.set_recording_file(filename)
                self.file_list_widget.set_selected_file(filename)
            
            # 刷新文件显示
            self.refresh_file_monitor_display()
            
            self.statusbar.showMessage(f"Auto-selected new file for recording: {filename}")
    
    @pyqtSlot(str, str)
    def on_file_status_changed(self, file_path: str, new_status: str):
        """处理文件状态变化事件"""
        # 简化处理，不再区分文件状态
        self.experiment_manager.on_file_status_changed(file_path, new_status)
    
    @pyqtSlot()
    def refresh_file_monitor_display(self):
        """刷新文件监控显示"""
        file_monitor = self.experiment_manager.get_file_monitor()
        
        if file_monitor.is_monitoring():
            # 更新文件信息
            monitored_files = file_monitor.get_monitored_files()
            
            # 更新文件列表
            if self.file_list_widget:
                self.file_list_widget.update_files(monitored_files)
            
            # 更新标签信息
            all_tags = set()
            for file_info in monitored_files.values():
                all_tags.update(file_info.get('tags', []))
            self.file_monitor_panel.update_tags(list(all_tags))
    
    @pyqtSlot(int)
    def on_record_selected(self, record_id: int):
        """处理记录选择 - 单个选择时的回调"""
        # 这里不需要更新按钮，因为on_records_multi_selected会处理
        pass
    
    @pyqtSlot()
    def edit_selected_record(self):
        """编辑选中的记录"""
        record_id = self.records_table.get_selected_record_id()
        if record_id:
            self.edit_record_by_id(record_id)
    
    @pyqtSlot(int)
    def edit_record_by_id(self, record_id: int):
        """根据ID编辑记录"""
        if not self.record_manager:
            return
        
        record = self.record_manager.get_record_by_id(record_id)
        if not record:
            QMessageBox.warning(self, "Error", "Record not found")
            return
        
        # 这里应该打开编辑对话框，暂时使用简单的输入框
        current_content = record.get('content', '')
        new_content, ok = QInputDialog.getMultiLineText(
            self, "Edit Record", "Edit observation content:", current_content
        )
        
        if ok and new_content.strip():
            try:
                self.record_manager.update_record(
                    record_id, new_content.strip(), record.get('quick_tags', [])
                )
                self.refresh_records()
                self.statusbar.showMessage("Record updated successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update record: {str(e)}")
    
    @pyqtSlot()
    def smart_delete_records(self):
        """智能删除按钮 - 自动根据选择数量判断删除单个还是多个记录"""
        record_ids = self.records_table.get_selected_record_ids()
        if not record_ids:
            QMessageBox.warning(self, "Warning", "No records selected")
            return
        
        # 根据选择数量确定操作类型和提示信息
        if len(record_ids) == 1:
            # 删除单个记录
            reply = QMessageBox.question(
                self, "Confirm Delete",
                "Are you sure you want to delete the selected record?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
        else:
            # 删除多个记录
            reply = QMessageBox.question(
                self, "Confirm Batch Delete",
                f"Are you sure you want to delete {len(record_ids)} selected records?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
        
        if reply == QMessageBox.Yes:
            try:
                success_count = 0
                for record_id in record_ids:
                    if self.record_manager.delete_record(record_id):
                        success_count += 1
                
                self.refresh_records()
                
                if len(record_ids) == 1:
                    if success_count > 0:
                        self.statusbar.showMessage("Record deleted successfully")
                    else:
                        QMessageBox.warning(self, "Error", "Failed to delete record")
                else:
                    self.statusbar.showMessage(f"Successfully deleted {success_count} of {len(record_ids)} records")
                
                # 保存状态
                self._save_app_state()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete records: {str(e)}")
    
    @pyqtSlot(str)
    def search_records(self, keyword: str):
        """搜索记录 - 在整个实验中搜索"""
        if not self.record_manager:
            return
        
        try:
            if keyword:
                records = self.record_manager.search_records(
                    keyword, None  # None 表示在所有组中搜索
                )
            else:
                records = self.record_manager.get_records_by_group(None)  # 获取所有记录
            
            formatted_records = [self.record_manager.format_record_for_display(r) for r in records]
            self.records_table.update_records(formatted_records)
            
            self.statusbar.showMessage(f"Found {len(records)} matching records")
            
        except Exception as e:
            self.statusbar.showMessage(f"Search failed: {str(e)}")
    
    @pyqtSlot(dict)
    def apply_filters(self, filters: dict):
        """应用筛选条件 - 在整个实验中筛选"""
        if not self.record_manager:
            return
        
        try:
            # 获取所有记录
            records = self.record_manager.get_records_by_group(None)  # 获取所有记录
            
            # 应用标签筛选
            if filters.get('tag'):
                records = self.record_manager.filter_records_by_tags(
                    records, [filters['tag']]
                )
            
            formatted_records = [self.record_manager.format_record_for_display(r) for r in records]
            self.records_table.update_records(formatted_records)
            
            self.statusbar.showMessage(f"Filtered to {len(records)} records")
            
        except Exception as e:
            self.statusbar.showMessage(f"Filter failed: {str(e)}")
    
    @pyqtSlot()
    def refresh_file_monitor_display(self):
        """刷新文件监控显示"""
        file_monitor = self.experiment_manager.get_file_monitor()
        
        if file_monitor.is_monitoring():
            # 更新文件信息
            monitored_files = file_monitor.get_monitored_files()
            
            # 更新文件列表
            if self.file_list_widget:
                self.file_list_widget.update_files(monitored_files)
            
            # 更新标签信息 - 使用组名提取标签
            group_tags = []
            group_info = self.experiment_manager.get_current_group_info()
            if group_info:
                from core.tag_extractor import TagExtractor
                tag_extractor = TagExtractor()
                group_tags = tag_extractor.extract_tags_from_group_name(group_info.get('name', ''))
            
            # 优先显示组标签，如果没有则显示文件标签
            if group_tags:
                self.file_monitor_panel.update_tags(group_tags)
            else:
                # 使用文件标签
                all_tags = set()
                for file_info in monitored_files.values():
                    all_tags.update(file_info.get('tags', []))
                self.file_monitor_panel.update_tags(list(all_tags))
        else:
            # 如果没有在监控，尝试显示数据库中的文件
            current_group_files = self.experiment_manager.get_current_group_files()
            if current_group_files and self.file_list_widget:
                # 将数据库文件转换为监控格式
                file_dict = {}
                for file_info in current_group_files:
                    file_path = file_info.get('file_path', '')
                    if os.path.exists(file_path):
                        file_dict[file_path] = {
                            'filename': file_info.get('filename', ''),
                            'tags': file_info.get('tags', [])
                        }
                self.file_list_widget.update_files(file_dict)
                
                # 显示组标签
                group_info = self.experiment_manager.get_current_group_info()
                if group_info:
                    from core.tag_extractor import TagExtractor
                    tag_extractor = TagExtractor()
                    group_tags = tag_extractor.extract_tags_from_group_name(group_info.get('name', ''))
                    if group_tags:
                        self.file_monitor_panel.update_tags(group_tags)
    
    @pyqtSlot()
    def show_debug_info(self):
        """显示调试信息"""
        info = []
        info.append("=== Experiment Recorder Debug Info ===")
        
        # 实验文件夹信息
        exp_folder = self.experiment_manager.get_experiment_folder()
        info.append(f"Experiment Folder: {exp_folder or 'None'}")
        
        # 当前组信息
        current_group_id = self.experiment_manager.get_current_group_id()
        info.append(f"Current Group ID: {current_group_id or 'None'}")
        
        if current_group_id:
            group_info = self.experiment_manager.get_current_group_info()
            if group_info:
                info.append(f"Group Name: {group_info.get('name', 'Unknown')}")
                info.append(f"Group Path: {group_info.get('folder_path', 'Unknown')}")
                
                # 检查组文件夹是否存在
                group_path = group_info.get('folder_path', '')
                if os.path.exists(group_path):
                    info.append(f"Group folder exists: Yes")
                    try:
                        files_in_folder = os.listdir(group_path)
                        info.append(f"Files in folder: {len(files_in_folder)}")
                        if files_in_folder:
                            info.append(f"File names: {', '.join(files_in_folder[:5])}{'...' if len(files_in_folder) > 5 else ''}")
                    except Exception as e:
                        info.append(f"Error reading folder: {e}")
                else:
                    info.append(f"Group folder exists: No")
        
        # 数据库中的文件
        db_files = self.experiment_manager.get_current_group_files()
        info.append(f"Files in database: {len(db_files)}")
        if db_files:
            for i, file_info in enumerate(db_files[:3]):
                info.append(f"  File {i+1}: {file_info.get('filename', 'Unknown')}")
        
        # 文件监控状态
        file_monitor = self.experiment_manager.get_file_monitor()
        info.append(f"File monitor active: {file_monitor.is_monitoring()}")
        
        if file_monitor.is_monitoring():
            monitored_files = file_monitor.get_monitored_files()
            info.append(f"Monitored files: {len(monitored_files)}")
        
        debug_text = "\n".join(info)
        
        # 显示在消息框中
        msg = QMessageBox()
        msg.setWindowTitle("Debug Information")
        msg.setText(debug_text)
        msg.setDetailedText(debug_text)  # 允许复制文本
        msg.exec_()  
        
        # 同时输出到控制台
        print(debug_text)
    
    @pyqtSlot(list)
    def on_quick_tags_changed(self, selected_tags: list):
        """快捷标签选择变化"""
        # 保存应用状态
        self._save_app_state()
    
    @pyqtSlot(list)
    def on_records_multi_selected(self, record_ids: list):
        """多个记录被选中"""
        count = len(record_ids)
        self.statusbar.showMessage(f"Selected {count} records")
        
        # 更新删除按钮文本以反映选择数量
        if hasattr(self, 'delete_button'):
            if count == 0:
                self.delete_button.setText("Delete")
            elif count == 1:
                self.delete_button.setText("Delete")
            else:
                self.delete_button.setText(f"Delete ({count})")
    

    
    def batch_export_records(self):
        """批量导出选中的记录"""
        record_ids = self.records_table.get_selected_record_ids()
        if not record_ids:
            QMessageBox.warning(self, "Warning", "No records selected")
            return
        
        # 获取选中的记录
        all_records = self.record_manager.get_records_by_group(None)
        selected_records = [r for r in all_records if r['id'] in record_ids]
        
        if not selected_records:
            QMessageBox.warning(self, "Warning", "No valid records to export")
            return
        
        # 选择导出文件
        default_filename = f"selected_records_{len(selected_records)}.xlsx"
        default_path = os.path.join(os.path.expanduser("~"), default_filename)
        
        file_path, file_filter = QFileDialog.getSaveFileName(
            self, "Export Selected Records",
            default_path,
            "Excel Files (*.xlsx);;Text Files (*.txt)"
        )
        
        if file_path:
            try:
                self._export_selected_records(file_path, selected_records)
                QMessageBox.information(self, "Success", f"Exported {len(selected_records)} records to {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export records: {str(e)}")
    
    def _export_selected_records(self, file_path: str, records: list):
        """导出选中的记录到文件"""
        def format_local_time(time_str: str) -> str:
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
            except (ValueError, TypeError):
                return time_str  # 返回原始字符串
        
        format_type = 'excel' if file_path.endswith('.xlsx') else 'txt'
        
        if format_type == 'excel':
            import pandas as pd
            
            # 准备数据
            data_rows = []
            for record in records:
                row = {
                    'Group': record.get('group_name', ''),
                    'File Name': record.get('filename', ''),
                    'Content': record.get('content', ''),
                    'Quick Tags': ', '.join(record.get('quick_tags', [])),
                    'Create Time': format_local_time(record.get('recorded_time', '')),
                    'Modified Time': format_local_time(record.get('modified_time', ''))
                }
                data_rows.append(row)
            
            df = pd.DataFrame(data_rows)
            
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Selected Records', index=False)
        
        else:  # txt format
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Selected Records Export\n")
                f.write(f"Total Records: {len(records)}\n")
                from datetime import datetime
                local_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"Export Time: {local_time}\n")
                f.write("=" * 80 + "\n\n")
                
                for i, record in enumerate(records, 1):
                    f.write(f"Record {i}:\n")
                    f.write(f"  Group: {record.get('group_name', '')}\n")
                    f.write(f"  File: {record.get('filename', '')}\n")
                    f.write(f"  Time: {format_local_time(record.get('recorded_time', ''))}\n")
                    f.write(f"  Quick Tags: {', '.join(record.get('quick_tags', []))}\n")
                    f.write(f"  Content: {record.get('content', '')}\n")
                    f.write("\n")
    
    def _save_app_state(self):
        """保存应用状态到文件，避免程序崩溃时丢失数据"""
        try:
            import json
            state_file = os.path.expanduser('~/.experiment_recorder_state.json')
            
            state_data = {
                'last_saved': datetime.now().isoformat(),
                'experiment_folder': self.experiment_manager.get_experiment_folder(),
                'current_group_id': self.experiment_manager.get_current_group_id(),
                'current_file_id': self.current_file_id,
                'observation_text': self.observation_text.toPlainText() if self.observation_text else '',
                'selected_tags': self.quick_tag_widget.get_selected_tags() if self.quick_tag_widget else [],
                'recording_file': self.file_list_widget.recording_file if self.file_list_widget else None
            }
            
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(state_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"保存应用状态失败: {e}")
    
    def _load_app_state(self):
        """加载应用状态"""
        try:
            import json
            state_file = os.path.expanduser('~/.experiment_recorder_state.json')
            
            if os.path.exists(state_file):
                with open(state_file, 'r', encoding='utf-8') as f:
                    state_data = json.load(f)
                
                # 恢复观察文本（如果有未保存的内容）
                saved_text = state_data.get('observation_text', '')
                if saved_text and self.observation_text:
                    self.observation_text.setPlainText(saved_text)
                
                # 恢复标签选择
                saved_tags = state_data.get('selected_tags', [])
                if saved_tags and self.quick_tag_widget:
                    self.quick_tag_widget.set_selected_tags(saved_tags)
                
                return state_data
                
        except Exception as e:
            print(f"加载应用状态失败: {e}")
            
        return None
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 保存应用状态
        self._save_app_state()
        
        self.experiment_manager.cleanup()
        event.accept()
