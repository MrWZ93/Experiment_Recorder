# Experiment Data Logger

A professional tool for tracking experimental operations and recording experimental phenomena with GUI interface.

## Features

- **File Monitoring**: Real-time monitoring of experiment folders for data file changes
- **Record Management**: Associate observations with data files automatically  
- **Quick Tags**: Fast tagging system for data quality, attention level, and environment conditions
- **Group Organization**: Organize experiments into groups with automatic folder management
- **Tag Extraction**: Automatically extract experimental conditions from file names
- **Data Export**: Export records to Excel or TXT format
- **Search & Filter**: Search and filter records by content, tags, or file status

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

## Quick Start

1. **Select Experiment Folder**: Click "Select Experiment Folder" to choose your main experiment directory
2. **Create New Group**: Click "New Group" to create a sub-experiment folder
3. **Monitor Files**: The software will automatically detect data files in the current group folder
4. **Record Observations**: Enter your experimental observations in the text area
5. **Add Quick Tags**: Select relevant tags (Normal/Abnormal, Important, etc.) 
6. **Save Record**: Click "Save Record" to associate your observation with the detected data file

## File Structure

```
Experiment_001/                 # Main experiment folder
├── Group_001/                  # Sub-experiment group
│   ├── temp1.dat              # Temporary files (detected automatically)
│   ├── temp2.dat              # Temporary files  
│   └── final_data.dat         # Final data file
├── Group_002/                  # Another group
│   └── ...
└── experiment_data.db          # SQLite database (auto-created)
```

## Technical Requirements

- Python 3.8+
- PyQt5
- watchdog
- pandas  
- openpyxl
- SQLite3 (included in Python)

## File Monitoring

The software monitors experiment folders and:
- Detects when data files are created/modified
- Identifies temporary vs final files based on stability (no changes for 5 seconds)
- Extracts experimental conditions from file names as tags
- Associates user records with the appropriate data files

## Tag System

**Quick Tags Categories:**
- **Quality**: Normal, Abnormal, Noisy, Suspicious
- **Attention**: Important, Retest, Discovery, Skip  
- **Environment**: Interference, Equipment_Issue, Condition_Change
- **Status**: Interrupted, Restarted, Completed

**Auto-extracted Tags** from filenames like "Temperature_25C Humidity_60% Trial_001.dat":
- Temperature:25C
- Humidity:60%  
- Trial:001

## Usage Tips

- Use descriptive folder and file names for better tag extraction
- Save records frequently during experiments
- Use Quick Tags to mark important observations
- Export data regularly for backup
- The software auto-saves all records to prevent data loss
