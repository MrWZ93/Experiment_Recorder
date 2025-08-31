#!/bin/bash
# Experiment Data Logger startup script for macOS/Linux

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 激活虚拟环境（如果存在）
if [ -d "$SCRIPT_DIR/.venv" ]; then
    echo "Activating virtual environment..."
    source "$SCRIPT_DIR/.venv/bin/activate"
fi

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Using Python version: $PYTHON_VERSION"

# 检查依赖
echo "Checking dependencies..."
python3 -c "
import sys
missing = []
try:
    import PyQt5
    print('✓ PyQt5 found')
except ImportError:
    missing.append('PyQt5')
    print('✗ PyQt5 not found')

try:
    import watchdog
    print('✓ watchdog found')
except ImportError:
    missing.append('watchdog')
    print('✗ watchdog not found')

try:
    import pandas
    print('✓ pandas found')
except ImportError:
    missing.append('pandas')
    print('✗ pandas not found')

try:
    import openpyxl
    print('✓ openpyxl found')
except ImportError:
    missing.append('openpyxl')
    print('✗ openpyxl not found')

if missing:
    print(f'Missing dependencies: {missing}')
    print('Please install with: pip install -r requirements.txt')
    sys.exit(1)
else:
    print('All dependencies satisfied!')
"

# 如果依赖检查失败，退出
if [ $? -ne 0 ]; then
    echo "Please install missing dependencies and try again."
    exit 1
fi

echo "Starting Experiment Data Logger..."
echo "==============================="

# 启动应用程序
cd "$SCRIPT_DIR"
python3 main.py

echo "Application closed."

# 如果使用了虚拟环境，退出虚拟环境
if [ -n "$VIRTUAL_ENV" ]; then
    deactivate
fi
