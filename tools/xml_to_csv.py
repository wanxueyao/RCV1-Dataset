#!/usr/bin/env python3
"""
xml_to_csv.py - 将 rcv1 目录中的 XML 文件转换为 CSV 格式

输入: rcv1/{date}/*.xml
输出: csv_files/{date}.csv

CSV 格式 (6 列):
- Number: 文档 ID
- Topics: 主题标签，多个标签使用 "|" 分隔，层级路径用 ">" 连接
- Regions: 地区标签，多个标签使用 "|" 分隔
- Industries: 行业标签，多个标签使用 "|" 分隔，层级路径用 ">" 连接
- Title: 文章标题
- Body: 文章正文

特性:
- 使用描述名称替代代码
- 只保留叶子节点路径（移除父节点）
- 多个标签之间使用 "|" 分隔（避免与标签中可能出现的逗号冲突）
- 无标签时用 None 占位
"""

import csv
import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).parent.parent
RCV1_DIR = ROOT / 'rcv1'
OUTPUT_DIR = ROOT / 'csv_files'
APPENDIX_DIR = ROOT / 'rcv1_appendix'

# 映射文件路径
TOPICS_HIER_FILE = APPENDIX_DIR / 'topics' / 'rcv1.topics.hier.orig.txt'
INDUSTRIES_HIER_FILE = APPENDIX_DIR / 'industries' / 'rcv1.industries.hier.txt'
REGION_CODES_FILE = APPENDIX_DIR / 'regions' / 'region_codes.txt'


# =============================================================================
# 加载映射表
# =============================================================================

def load_topics_hierarchy():
    """
    加载 Topics 层级结构
    
    格式: parent: X child: Y child-description: Z
    
    Returns:
        code_to_desc: Dict[code -> description]
        parent_map: Dict[child_code -> parent_code]
    """
    code_to_desc = {}
    parent_map = {}
    
    pattern = r'parent:\s*(\S+)\s+child:\s*(\S+)\s+child-description:\s*(.+)'
    
    with open(TOPICS_HIER_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.match(pattern, line.strip())
            if match:
                parent, child, desc = match.groups()
                code_to_desc[child] = desc.strip()
                if parent != 'None' and parent != 'Root':
                    parent_map[child] = parent
    
    return code_to_desc, parent_map


def load_industries_hierarchy():
    """
    加载 Industries 层级结构
    
    格式: pp: X  pu: Y  cp: Z  cu: W  cd: DESCRIPTION
    使用 cu (child used) 作为主键
    
    Returns:
        code_to_desc: Dict[code -> description]
        parent_map: Dict[child_code -> parent_code]
    """
    code_to_desc = {}
    parent_map = {}
    
    pattern = r'pp:\s*(\S+)\s+pu:\s*(\S+)\s+cp:\s*(\S+)\s+cu:\s*(\S+)\s+cd:\s*(.+)'
    
    with open(INDUSTRIES_HIER_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.match(pattern, line.strip())
            if match:
                pp, pu, cp, cu, cd = match.groups()
                code_to_desc[cu] = cd.strip()
                # 同时保存 cp 到 description 的映射（用于 XML 中的代码匹配）
                code_to_desc[cp] = cd.strip()
                if pu not in ('None', 'Root'):
                    parent_map[cu] = pu
                    parent_map[cp] = pu
    
    return code_to_desc, parent_map


def load_region_codes():
    """
    加载 Region 代码映射
    
    格式: CODE\tDESCRIPTION
    
    Returns:
        Dict[code -> description]
    """
    code_to_desc = {}
    
    with open(REGION_CODES_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(';'):
                continue
            
            parts = line.split('\t')
            if len(parts) >= 2:
                code = parts[0].strip()
                desc = parts[1].strip()
                if code and desc:
                    code_to_desc[code] = desc
    
    return code_to_desc


# =============================================================================
# 构建层级路径
# =============================================================================

def build_hierarchy_path(code: str, code_to_desc: dict, parent_map: dict) -> str:
    """
    构建从根到当前节点的完整层级路径
    
    Args:
        code: 节点代码
        code_to_desc: 代码到描述的映射
        parent_map: 子节点到父节点的映射
    
    Returns:
        层级路径字符串，如 "ECONOMICS>TRADE/RESERVES>MERCHANDISE TRADE"
    """
    path_parts = []
    current = code
    
    # 向上遍历到根节点
    while current:
        desc = code_to_desc.get(current, current)
        path_parts.append(desc)
        current = parent_map.get(current)
    
    # 反转得到从根到叶的路径
    path_parts.reverse()
    return '>'.join(path_parts)


def filter_leaf_paths(paths: list) -> list:
    """
    过滤掉父节点路径，只保留叶子节点
    
    例如: ["a", "a>b"] -> ["a>b"]
    """
    if not paths:
        return paths
    
    # 排序使父路径在前
    sorted_paths = sorted(paths, key=len)
    result = []
    
    for path in sorted_paths:
        # 检查是否是其他路径的前缀
        is_prefix = False
        for other in paths:
            if other != path and other.startswith(path + '>'):
                is_prefix = True
                break
        if not is_prefix:
            result.append(path)
    
    return result


# =============================================================================
# XML 解析
# =============================================================================

def parse_xml_file(xml_path: Path, 
                   topics_desc: dict, topics_parent: dict,
                   industries_desc: dict, industries_parent: dict,
                   region_desc: dict) -> dict:
    """
    解析单个 XML 文件
    
    Returns:
        Dict with keys: number, topics, regions, industries, title, body
    """
    try:
        tree = ET.parse(str(xml_path))
        root = tree.getroot()
    except ET.ParseError:
        return None
    
    # 提取 number/itemid
    number = root.get('itemid', '')
    if not number:
        # 从文件名提取
        match = re.match(r'(\d+)newsML\.xml', xml_path.name)
        if match:
            number = match.group(1)
    
    # 提取标题
    headline_elem = root.find('.//headline')
    title = headline_elem.text.strip() if headline_elem is not None and headline_elem.text else ''
    
    # 提取正文
    text_elem = root.find('.//text')
    body_parts = []
    if text_elem is not None:
        for p in text_elem.findall('.//p'):
            if p.text:
                body_parts.append(p.text.strip())
    body = '  '.join(body_parts)
    
    # 分别提取三类标签
    topics_labels = []
    regions_labels = []
    industries_labels = []
    
    metadata = root.find('metadata')
    if metadata is not None:
        for codes_elem in metadata.findall('codes'):
            class_attr = codes_elem.get('class', '')
            
            for code_elem in codes_elem.findall('code'):
                code = code_elem.get('code', '')
                if not code:
                    continue
                
                if 'topics' in class_attr:
                    # Topics: 构建层级路径
                    if code in topics_desc:
                        path = build_hierarchy_path(code, topics_desc, topics_parent)
                        topics_labels.append(path)
                
                elif 'industries' in class_attr:
                    # Industries: 构建层级路径
                    if code in industries_desc:
                        path = build_hierarchy_path(code, industries_desc, industries_parent)
                        industries_labels.append(path)
                
                elif 'countries' in class_attr:
                    # Regions: 直接映射（无层级）
                    if code in region_desc:
                        regions_labels.append(region_desc[code])
    
    # 过滤掉父节点，只保留叶子节点
    topics_labels = filter_leaf_paths(topics_labels)
    industries_labels = filter_leaf_paths(industries_labels)
    # Regions 无层级，不需要过滤
    
    # 去重并排序
    topics_labels = sorted(set(topics_labels))
    regions_labels = sorted(set(regions_labels))
    industries_labels = sorted(set(industries_labels))
    
    # 没有标签时使用 None
    topics_str = '|'.join(topics_labels) if topics_labels else 'None'
    regions_str = '|'.join(regions_labels) if regions_labels else 'None'
    industries_str = '|'.join(industries_labels) if industries_labels else 'None'
    
    return {
        'number': number,
        'topics': topics_str,
        'regions': regions_str,
        'industries': industries_str,
        'title': title,
        'body': body
    }


# =============================================================================
# 主函数
# =============================================================================

def process_date_folder(date_dir: Path,
                        topics_desc: dict, topics_parent: dict,
                        industries_desc: dict, industries_parent: dict,
                        region_desc: dict) -> int:
    """
    处理单个日期文件夹
    
    Returns:
        处理的文件数
    """
    date_name = date_dir.name
    output_file = OUTPUT_DIR / f'{date_name}.csv'
    
    xml_files = sorted(date_dir.glob('*.xml'))
    if not xml_files:
        return 0
    
    rows = []
    for xml_path in xml_files:
        result = parse_xml_file(xml_path, 
                                topics_desc, topics_parent,
                                industries_desc, industries_parent,
                                region_desc)
        if result:
            rows.append(result)
    
    if not rows:
        return 0
    
    # 写入 CSV (6 列)
    fieldnames = ['Number', 'Topics', 'Regions', 'Industries', 'Title', 'Body']
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                'Number': row['number'],
                'Topics': row['topics'],
                'Regions': row['regions'],
                'Industries': row['industries'],
                'Title': row['title'],
                'Body': row['body']
            })
    
    return len(rows)


def main():
    print("=" * 60)
    print("RCV1 XML to CSV 转换工具")
    print("=" * 60)
    
    # 创建输出目录
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    # 加载映射表
    print("\n加载映射表...")
    topics_desc, topics_parent = load_topics_hierarchy()
    print(f"  Topics: {len(topics_desc)} 个代码")
    
    industries_desc, industries_parent = load_industries_hierarchy()
    print(f"  Industries: {len(industries_desc)} 个代码")
    
    region_desc = load_region_codes()
    print(f"  Regions: {len(region_desc)} 个代码")
    
    # 获取所有日期文件夹
    date_dirs = sorted([d for d in RCV1_DIR.iterdir() if d.is_dir() and d.name.startswith('199')])
    print(f"\n找到 {len(date_dirs)} 个日期文件夹")
    
    # 处理每个日期文件夹
    total_files = 0
    for i, date_dir in enumerate(date_dirs):
        count = process_date_folder(date_dir,
                                    topics_desc, topics_parent,
                                    industries_desc, industries_parent,
                                    region_desc)
        total_files += count
        
        if (i + 1) % 50 == 0:
            print(f"进度: {i + 1}/{len(date_dirs)} 文件夹，已处理 {total_files} 个文件")
    
    print("\n" + "=" * 60)
    print(f"转换完成!")
    print(f"处理日期文件夹: {len(date_dirs)}")
    print(f"转换 XML 文件: {total_files}")
    print(f"输出目录: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == '__main__':
    main()
