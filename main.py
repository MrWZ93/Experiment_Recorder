#!/usr/bin/env python3
"""
实验数据记录软件
主入口文件

功能说明：
- 监控实验文件夹中的数据文件变化
- 记录实验观察现象和快捷标签
- 管理实验组和数据文件的关联
- 导出实验记录到Excel或TXT格式

使用方法：
python main.py
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap, QFont

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from gui import MainWindow
from utils import ensure_directory_exists


class ExperimentRecorderApp(QApplication):
    """实验记录应用程序类"""
    
    def __init__(self, argv):
        super().__init__(argv)
        self.main_window = None
        self.setup_app_properties()
        self.check_dependencies()
    
    def setup_app_properties(self):
        """设置应用程序属性"""
        self.setApplicationName("Experiment Data Logger")
        self.setApplicationVersion("1.0.0")
        self.setOrganizationName("Research Lab")
        self.setApplicationDisplayName("Experiment Data Logger")
        
        # 设置应用程序字体
        font = QFont()
        font.setPointSize(10)
        self.setFont(font)
    
    def check_dependencies(self):
        """检查依赖项"""
        missing_modules = []
        
        try:
            import watchdog
        except ImportError:
            missing_modules.append("watchdog")
        
        try:
            import pandas
        except ImportError:
            missing_modules.append("pandas")
        
        try:
            import openpyxl
        except ImportError:
            missing_modules.append("openpyxl")
        
        if missing_modules:
            QMessageBox.critical(
                None,
                "Missing Dependencies",
                f"The following required modules are missing:\n\n" +
                "\n".join(f"- {module}" for module in missing_modules) +
                f"\n\nPlease install them using:\n" +
                f"pip install {' '.join(missing_modules)}"
            )
            sys.exit(1)
    
    def show_splash_screen(self):
        """显示启动画面"""
        # 创建简单的启动画面
        splash_pix = QPixmap(400, 300)
        splash_pix.fill(Qt.white)
        
        splash = QSplashScreen(splash_pix, Qt.WindowStaysOnTopHint)
        splash.setMask(splash_pix.mask())
        
        splash.show()
        splash.showMessage(
            "Loading Experiment Data Logger...", 
            Qt.AlignCenter | Qt.AlignBottom, 
            Qt.black
        )
        
        # 处理事件以显示启动画面
        self.processEvents()
        
        return splash
    
    def initialize_main_window(self):
        """初始化主窗口"""
        try:
            self.main_window = MainWindow()
            return True
        except Exception as e:
            QMessageBox.critical(
                None,
                "Initialization Error", 
                f"Failed to initialize the application:\n\n{str(e)}"
            )
            return False
    
    def run(self):
        """运行应用程序"""
        # 显示启动画面
        splash = self.show_splash_screen()
        
        # 延迟加载主窗口
        QTimer.singleShot(1500, lambda: self._delayed_startup(splash))
        
        return self.exec_()
    
    def _delayed_startup(self, splash):
        """延迟启动主窗口"""
        if self.initialize_main_window():
            splash.finish(self.main_window)
            self.main_window.show()
        else:
            splash.close()
            self.quit()


def setup_application_directories():
    """设置应用程序所需的目录"""
    # 创建用户数据目录
    user_data_dir = os.path.expanduser("~/.experiment_recorder")
    ensure_directory_exists(user_data_dir)
    
    # 创建日志目录
    log_dir = os.path.join(user_data_dir, "logs")
    ensure_directory_exists(log_dir)
    
    # 创建备份目录
    backup_dir = os.path.join(user_data_dir, "backups")
    ensure_directory_exists(backup_dir)
    
    return user_data_dir, log_dir, backup_dir


def setup_logging():
    """设置日志记录"""
    import logging
    from datetime import datetime
    
    user_data_dir, log_dir, _ = setup_application_directories()
    
    # 创建日志文件名
    log_filename = datetime.now().strftime("experiment_recorder_%Y%m%d.log")
    log_path = os.path.join(log_dir, log_filename)
    
    # 配置日志格式
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Application starting...")
    logger.info(f"Log file: {log_path}")
    
    return logger


def handle_exception(exc_type, exc_value, exc_traceback):
    """全局异常处理器"""
    import traceback
    import logging
    
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    logger = logging.getLogger(__name__)
    logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))
    
    # 显示错误对话框
    error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    
    app = QApplication.instance()
    if app:
        QMessageBox.critical(
            None,
            "Critical Error",
            f"An unexpected error occurred:\n\n{str(exc_value)}\n\n"
            f"Please check the log file for details."
        )


def main():
    """主函数"""
    # 设置异常处理
    sys.excepthook = handle_exception
    
    # 设置日志
    logger = setup_logging()
    
    try:
        # 创建应用程序
        app = ExperimentRecorderApp(sys.argv)
        
        logger.info("Starting application...")
        
        # 运行应用程序
        exit_code = app.run()
        
        logger.info(f"Application exited with code: {exit_code}")
        return exit_code
        
    except Exception as e:
        logger.critical(f"Failed to start application: {e}")
        if QApplication.instance():
            QMessageBox.critical(
                None,
                "Startup Error",
                f"Failed to start the application:\n\n{str(e)}"
            )
        return 1
    
    finally:
        logger.info("Application shutdown complete")


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
