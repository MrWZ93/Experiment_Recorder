"""
UI样式定义
定义应用程序的样式表和主题
"""

def get_app_stylesheet():
    """获取应用程序主样式表"""
    return """
    /* 主窗口样式 */
    QMainWindow {
        background-color: #f5f5f5;
        color: #333333;
    }
    
    /* 工具栏样式 */
    QToolBar {
        background-color: #e0e0e0;
        border: 1px solid #c0c0c0;
        padding: 5px;
        spacing: 10px;
    }
    
    QToolBar QToolButton {
        background-color: #ffffff;
        border: 1px solid #c0c0c0;
        border-radius: 4px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 500;
    }
    
    QToolBar QToolButton:hover {
        background-color: #f0f0f0;
        border-color: #a0a0a0;
    }
    
    QToolBar QToolButton:pressed {
        background-color: #e0e0e0;
        border-color: #808080;
    }
    
    /* 状态面板样式 */
    .status-panel {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        border-radius: 6px;
        padding: 10px;
        margin: 5px;
    }
    
    .status-label {
        font-size: 14px;
        font-weight: 600;
        color: #444444;
        margin-bottom: 5px;
    }
    
    .status-value {
        font-size: 13px;
        color: #666666;
        font-family: 'Monaco', 'Menlo', 'Courier', monospace;
    }
    
    /* 文件监控面板样式 */
    .file-monitor-panel {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        border-radius: 6px;
        padding: 10px;
        margin: 5px;
    }
    
    /* 文件列表组件样式 */
    .file-list-widget {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        border-radius: 6px;
        padding: 10px;
        margin: 5px;
    }
    
    QListWidget {
        background-color: #fafafa;
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        font-family: 'Monaco', 'Menlo', 'Courier', monospace;
        font-size: 12px;
        selection-background-color: #4a90e2;
    }
    
    QListWidget::item {
        padding: 5px;
        border-bottom: 1px solid #eeeeee;
    }
    
    QListWidget::item:hover {
        background-color: #e3f2fd;
    }
    
    QListWidget::item:selected {
        background-color: #4a90e2;
        color: white;
    }
    
    /* 文件状态样式 */
    .file-status-final {
        color: #28a745;
        font-weight: 600;
    }
    
    .file-status-recording {
        color: #dc3545;
        font-weight: 600;
    }
    
    .file-status-temporary {
        color: #ffc107;
        font-weight: 500;
    }
    
    .file-list {
        background-color: #fafafa;
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        padding: 8px;
        font-family: 'Monaco', 'Menlo', 'Courier', monospace;
        font-size: 12px;
    }
    
    /* 记录输入面板样式 */
    .record-input-panel {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        border-radius: 6px;
        padding: 10px;
        margin: 5px;
    }
    
    QTextEdit {
        border: 1px solid #c0c0c0;
        border-radius: 4px;
        padding: 8px;
        font-size: 13px;
        line-height: 1.4;
    }
    
    QTextEdit:focus {
        border-color: #4a90e2;
        outline: none;
    }
    
    /* 快捷标签按钮样式 */
    .quick-tag-button {
        background-color: #f8f9fa;
        border: 1px solid #d1d3d4;
        border-radius: 20px;
        padding: 6px 14px;
        margin: 3px;
        font-size: 12px;
        font-weight: 500;
    }
    
    .quick-tag-button:hover {
        background-color: #e9ecef;
        border-color: #adb5bd;
    }
    
    .quick-tag-button:checked {
        background-color: #4a90e2;
        color: white;
        border-color: #4a90e2;
    }
    
    /* 质量类标签 */
    .tag-quality-normal:checked {
        background-color: #28a745;
        border-color: #28a745;
    }
    
    .tag-quality-abnormal:checked {
        background-color: #dc3545;
        border-color: #dc3545;
    }
    
    .tag-quality-noisy:checked {
        background-color: #ffc107;
        border-color: #ffc107;
        color: #333;
    }
    
    .tag-quality-suspicious:checked {
        background-color: #fd7e14;
        border-color: #fd7e14;
    }
    
    /* 注意类标签 */
    .tag-attention-important:checked {
        background-color: #e83e8c;
        border-color: #e83e8c;
    }
    
    .tag-attention-retest:checked {
        background-color: #6610f2;
        border-color: #6610f2;
    }
    
    .tag-attention-discovery:checked {
        background-color: #20c997;
        border-color: #20c997;
    }
    
    .tag-attention-skip:checked {
        background-color: #6c757d;
        border-color: #6c757d;
    }
    
    /* 保存按钮样式 */
    .save-button {
        background-color: #4a90e2;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 10px 24px;
        font-size: 14px;
        font-weight: 600;
    }
    
    .save-button:hover {
        background-color: #357abd;
    }
    
    .save-button:pressed {
        background-color: #2968a3;
    }
    
    .save-button:disabled {
        background-color: #c0c0c0;
        color: #808080;
    }
    
    /* 记录历史面板样式 */
    .records-panel {
        background-color: #ffffff;
        border: 1px solid #d0d0d0;
        border-radius: 6px;
        padding: 10px;
        margin: 5px;
    }
    
    QTableWidget {
        gridline-color: #e0e0e0;
        background-color: #ffffff;
        alternate-background-color: #f8f9fa;
        selection-background-color: #e3f2fd;
        border: 1px solid #d0d0d0;
        border-radius: 4px;
    }
    
    QTableWidget::item {
        padding: 8px;
        border: none;
    }
    
    QTableWidget::item:selected {
        background-color: #bbdefb;
        color: #1565c0;
    }
    
    QHeaderView::section {
        background-color: #f1f3f4;
        color: #444444;
        padding: 8px;
        border: none;
        border-bottom: 1px solid #d0d0d0;
        font-weight: 600;
    }
    
    /* 搜索和筛选控件样式 */
    QLineEdit {
        border: 1px solid #c0c0c0;
        border-radius: 4px;
        padding: 8px 12px;
        font-size: 13px;
    }
    
    QLineEdit:focus {
        border-color: #4a90e2;
        outline: none;
    }
    
    QComboBox {
        border: 1px solid #c0c0c0;
        border-radius: 4px;
        padding: 6px 12px;
        font-size: 13px;
        min-width: 100px;
    }
    
    QComboBox:focus {
        border-color: #4a90e2;
    }
    
    QComboBox::drop-down {
        border: none;
        width: 20px;
    }
    
    QComboBox::down-arrow {
        image: none;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-top: 6px solid #666666;
        width: 0;
        height: 0;
    }
    
    /* 状态指示器样式 */
    .status-monitoring {
        color: #28a745;
        font-weight: 600;
    }
    
    .status-stopped {
        color: #dc3545;
        font-weight: 600;
    }
    
    .status-processing {
        color: #ffc107;
        font-weight: 600;
    }
    
    .file-status-final {
        color: #28a745;
        font-weight: 500;
    }
    
    .file-status-temporary {
        color: #fd7e14;
        font-weight: 500;
    }
    
    /* 分割线样式 */
    QSplitter::handle {
        background-color: #d0d0d0;
        width: 2px;
        height: 2px;
    }
    
    QSplitter::handle:hover {
        background-color: #4a90e2;
    }
    
    /* 滚动条样式 */
    QScrollBar:vertical {
        background-color: #f5f5f5;
        width: 12px;
        border-radius: 6px;
    }
    
    QScrollBar::handle:vertical {
        background-color: #c0c0c0;
        border-radius: 6px;
        min-height: 20px;
        margin: 2px;
    }
    
    QScrollBar::handle:vertical:hover {
        background-color: #a0a0a0;
    }
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    
    /* 分组框样式 */
    QGroupBox {
        font-size: 14px;
        font-weight: 600;
        color: #444444;
        border: 1px solid #d0d0d0;
        border-radius: 6px;
        margin-top: 10px;
        padding-top: 10px;
    }
    
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px 0 5px;
        background-color: #f5f5f5;
    }
    
    /* 紧凑面板样式 */
    .status-panel {
        margin: 2px;
        padding: 6px;
    }
    
    .file-monitor-panel {
        margin: 2px;
        padding: 6px;
    }
    
    .file-list-widget {
        margin: 2px;
        padding: 6px;
    }
    
    .record-input-panel {
        margin: 2px;
        padding: 6px;
    }
    
    /* 文件高亮样式 */
    .file-recording {
        background-color: #c8e6c9 !important;
        border: 2px solid #4caf50 !important;
        font-weight: bold;
    }
    
    .file-selected {
        background-color: #e3f2fd !important;
        border: 1px solid #2196f3 !important;
    }
    
    /* 批量操作按钮样式 */
    .batch-button {
        background-color: #17a2b8;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 500;
        margin: 0 2px;
    }
    
    .batch-button:hover {
        background-color: #138496;
    }
    
    .batch-delete-button {
        background-color: #dc3545;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 500;
        margin: 0 2px;
    }
    
    .batch-delete-button:hover {
        background-color: #c82333;
    }
    
    /* 多选树形控件样式 */
    QTreeWidget::item:selected {
        background-color: #bbdefb;
        color: #1565c0;
    }
    
    QTreeWidget::item:hover {
        background-color: #e1f5fe;
    }
    
    /* 状态保存指示器 */
    .state-saved {
        color: #28a745;
        font-size: 11px;
    }
    
    .state-saving {
        color: #ffc107;
        font-size: 11px;
    }
    """

def get_dark_theme_stylesheet():
    """获取深色主题样式表"""
    return """
    /* 深色主题 */
    QMainWindow {
        background-color: #2b2b2b;
        color: #ffffff;
    }
    
    QToolBar {
        background-color: #3c3c3c;
        border: 1px solid #555555;
    }
    
    QToolBar QToolButton {
        background-color: #404040;
        border: 1px solid #555555;
        color: #ffffff;
    }
    
    QToolBar QToolButton:hover {
        background-color: #4a4a4a;
        border-color: #666666;
    }
    
    .status-panel, .file-monitor-panel, .record-input-panel, .records-panel {
        background-color: #3c3c3c;
        border: 1px solid #555555;
        color: #ffffff;
    }
    
    QTextEdit, QLineEdit, QComboBox {
        background-color: #404040;
        border: 1px solid #555555;
        color: #ffffff;
    }
    
    QTextEdit:focus, QLineEdit:focus, QComboBox:focus {
        border-color: #4a90e2;
    }
    
    QTableWidget {
        background-color: #3c3c3c;
        alternate-background-color: #404040;
        gridline-color: #555555;
        color: #ffffff;
    }
    
    QHeaderView::section {
        background-color: #2b2b2b;
        color: #ffffff;
        border-bottom: 1px solid #555555;
    }
    """

def get_button_style(button_type: str = "default") -> str:
    """获取特定按钮的样式"""
    styles = {
        "default": """
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
                border-color: #a0a0a0;
            }
            QPushButton:pressed {
                background-color: #e0e0e0;
            }
        """,
        "primary": """
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 24px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #357abd;
            }
            QPushButton:pressed {
                background-color: #2968a3;
            }
            QPushButton:disabled {
                background-color: #c0c0c0;
                color: #808080;
            }
        """,
        "danger": """
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
            QPushButton:pressed {
                background-color: #bd2130;
            }
        """,
        "success": """
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
        """
    }
    
    return styles.get(button_type, styles["default"])
