"""
Tag提取模块
从文件名中提取实验条件标签
"""
import re
import os
from typing import List, Dict


class TagExtractor:
    def __init__(self):
        """初始化Tag提取器"""
        # 常见的分隔符
        self.delimiters = [' ', '_', '-', '.']
        
        # 常见的单位模式
        self.unit_patterns = [
            r'(\d+\.?\d*)(C|F|K)',  # 温度单位
            r'(\d+\.?\d*)(%|percent)',  # 百分比
            r'(\d+\.?\d*)(atm|bar|pa|kpa|mpa)',  # 压力单位
            r'(\d+\.?\d*)(hz|khz|mhz)',  # 频率单位
            r'(\d+\.?\d*)(v|mv|kv)',  # 电压单位
            r'(\d+\.?\d*)(a|ma|ka)',  # 电流单位
            r'(\d+\.?\d*)(m|mm|cm|km)',  # 长度单位
            r'(\d+\.?\d*)(g|kg|mg)',  # 重量单位
            r'(\d+\.?\d*)(s|ms|min|h)',  # 时间单位
        ]
        
        # 支持的文件格式和对应的标签
        self.file_format_tags = {
            '.abf': ['Format:ABF', 'Type:Electrophysiology', 'Source:Axon'],
            '.tdms': ['Format:TDMS', 'Type:LabVIEW', 'Source:NI']
        }
    
    def extract_tags_from_filename(self, filename: str) -> List[str]:
        """从文件名提取标签 - 针对实验条件命名规则"""
        # 获取文件名（不包括扩展名）
        name_without_ext, ext = os.path.splitext(filename)
        
        # 这个方法主要用于提取文件格式信息，实验条件标签由extract_tags_from_group_name提取
        tags = []
        
        # 根据文件扩展名添加标签
        ext = ext.lower()
        if ext in self.file_format_tags:
            tags.extend(self.file_format_tags[ext])
        
        return tags
    
    def _parse_parts_old(self, parts: List[str]) -> List[str]:
        """解析文件名部分，识别键值对"""
        tags = []
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # 检查是否匹配单位模式
            tag = self._match_unit_patterns(part)
            if tag:
                tags.append(tag)
            else:
                # 检查是否是键值对格式 (key=value 或 keyvalue)
                tag = self._parse_key_value(part)
                if tag:
                    tags.append(tag)
                else:
                    # 作为单独的标签
                    tags.append(f"Label:{part}")
        
        return tags
    
    def _match_unit_patterns(self, text: str) -> str:
        """匹配单位模式"""
        text_lower = text.lower()
        for pattern in self.unit_patterns:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                value = match.group(1)
                unit = match.group(2)
                # 尝试从前面提取参数名
                prefix = text[:match.start()].strip('_-')
                if prefix:
                    return f"{prefix}:{value}{unit}"
                else:
                    return f"Value:{value}{unit}"
        return None
    
    def _parse_key_value(self, part: str) -> str:
        """解析键值对"""
        # 检查 key=value 格式
        if '=' in part:
            key, value = part.split('=', 1)
            return f"{key.strip()}:{value.strip()}"
        
        # 检查数字结尾模式 (如 Trial001, Test123)
        match = re.match(r'([A-Za-z]+)(\d+)', part)
        if match:
            key = match.group(1)
            value = match.group(2)
            return f"{key}:{value}"
        
        return None
    
    def _extract_from_camelcase_or_patterns(self, text: str) -> List[str]:
        """从驼峰命名或其他模式中提取标签"""
        tags = []
        
        # 尝试驼峰命名分割
        camel_parts = re.findall(r'[A-Z][a-z]*|\d+', text)
        if len(camel_parts) > 1:
            for i, part in enumerate(camel_parts):
                tags.append(f"Part{i+1}:{part}")
        
        # 如果还是没有找到，整个文件名作为一个标签
        if not tags:
            tags.append(f"Filename:{text}")
        
        return tags
    
    def extract_tags_from_folder(self, folder_path: str) -> List[str]:
        """从文件夹名称提取标签"""
        folder_name = os.path.basename(folder_path)
        return self.extract_tags_from_group_name(folder_name)
    
    def extract_tags_from_group_name(self, group_name: str) -> List[str]:
        """
        从实验组名称提取标签
        命名规则: "P2_1-5CH-PC_150mM KCl_1uM Ala"
        按下划线分隔解析
        """
        if not group_name or not group_name.strip():
            return []
        
        # 按下划线分隔
        parts = group_name.split('_')
        
        # 过滤空字符串并去除空格
        tags = []
        for part in parts:
            part = part.strip()
            if part:  # 只添加非空的部分
                tags.append(part)
        
        return tags
    
    def standardize_tags(self, tags: List[str]) -> List[str]:
        """标准化标签格式"""
        standardized = []
        for tag in tags:
            if ':' not in tag:
                tag = f"Label:{tag}"
            
            # 清理和标准化
            key, value = tag.split(':', 1)
            key = key.strip().title()
            value = value.strip()
            
            # 移除特殊字符
            key = re.sub(r'[^\w]', '', key)
            
            standardized.append(f"{key}:{value}")
        
        return standardized
    
    def get_tag_categories(self) -> Dict[str, List[str]]:
        """获取标签分类"""
        return {
            'Temperature': ['C', 'F', 'K', 'celsius', 'fahrenheit', 'kelvin'],
            'Pressure': ['atm', 'bar', 'pa', 'kpa', 'mpa', 'pascal'],
            'Percentage': ['%', 'percent', 'pct'],
            'Frequency': ['hz', 'khz', 'mhz', 'ghz'],
            'Voltage': ['v', 'mv', 'kv', 'volt'],
            'Current': ['a', 'ma', 'ka', 'amp', 'ampere'],
            'Distance': ['m', 'mm', 'cm', 'km', 'meter'],
            'Weight': ['g', 'kg', 'mg', 'gram'],
            'Time': ['s', 'ms', 'min', 'h', 'hour', 'second', 'minute'],
            'Trial': ['trial', 'test', 'run', 'experiment', 'sample']
        }
    
    def categorize_tag(self, tag: str) -> str:
        """对标签进行分类"""
        if ':' not in tag:
            return 'Unknown'
        
        key, value = tag.split(':', 1)
        key_lower = key.lower()
        value_lower = value.lower()
        
        categories = self.get_tag_categories()
        
        for category, keywords in categories.items():
            if key_lower in [kw.lower() for kw in keywords]:
                return category
            if any(kw.lower() in value_lower for kw in keywords):
                return category
        
        return 'Custom'
