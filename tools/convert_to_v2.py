#!/usr/bin/env python3
"""
convert_to_v2.py - 将 RCV1 数据集原地修正为 RCV1-v2 版本

功能：
1. 删除不在 RCV1-v2 有效 ID 列表中的 XML 文件
2. 更新有效 XML 文件中的 Topics, Industries, Regions 标签

数据源：
- rcv1_appendix/v1_to_v2/rcv1v2-ids.dat: 有效文档 ID 列表
- rcv1_appendix/v1_to_v2/rcv1-v2.topics.qrels: 修正后的主题标签
- rcv1_appendix/v1_to_v2/rcv1-v2.industries.qrels: 修正后的行业标签
- rcv1_appendix/v1_to_v2/rcv1-v2.regions.qrels: 修正后的地区标签

作者: Gemini Assistant
日期: 2026-01-16
"""

import os
import re
import logging
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set
import xml.etree.ElementTree as ET

# ============================================================================
# 配置日志
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ============================================================================
# 路径配置
# ============================================================================
ROOT = Path(__file__).parent
RCV1_DIR = ROOT / 'rcv1'
V1_TO_V2_DIR = ROOT / 'rcv1_appendix' / 'v1_to_v2'

IDS_FILE = V1_TO_V2_DIR / 'rcv1v2-ids.dat'
TOPICS_QRELS = V1_TO_V2_DIR / 'rcv1-v2.topics.qrels'
INDUSTRIES_QRELS = V1_TO_V2_DIR / 'rcv1-v2.industries.qrels'
REGIONS_QRELS = V1_TO_V2_DIR / 'rcv1-v2.regions.qrels'


def load_valid_ids(filepath: Path) -> Set[str]:
    """
    加载有效文档 ID 列表
    
    文件格式: 每行一个文档 ID
    例如:
        2286
        2287
        2288
    
    Returns:
        Set[str]: 有效 ID 集合
    """
    logger.info(f"正在加载有效 ID 列表: {filepath}")
    
    with open(filepath, 'r', encoding='ascii') as f:
        ids = {line.strip() for line in f if line.strip()}
    
    logger.info(f"加载完成，共 {len(ids):,} 个有效 ID")
    return ids


def load_qrels(filepath: Path) -> Dict[str, List[str]]:
    """
    加载 QRELS 文件（标签映射）
    
    文件格式: LABEL DOCID 1
    例如:
        E11 2286 1
        ECAT 2286 1
        M11 2286 1
    
    Returns:
        Dict[str, List[str]]: 文档 ID -> 标签列表的映射
    """
    logger.info(f"正在加载 QRELS 文件: {filepath}")
    
    doc_labels: Dict[str, List[str]] = defaultdict(list)
    
    with open(filepath, 'r', encoding='ascii') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 2:
                label, doc_id = parts[0], parts[1]
                doc_labels[doc_id].append(label)
    
    logger.info(f"加载完成，共 {len(doc_labels):,} 个文档的标签数据")
    return dict(doc_labels)


def extract_doc_id_from_filename(filename: str) -> str:
    """
    从文件名提取文档 ID
    
    文件名格式: {id}newsML.xml
    例如: 2286newsML.xml -> 2286
    """
    match = re.match(r'(\d+)newsML\.xml', filename)
    if match:
        return match.group(1)
    return ""


def build_codes_element(class_name: str, codes: List[str], date_str: str) -> ET.Element:
    """
    构建 <codes> XML 元素
    
    Args:
        class_name: codes 元素的 class 属性值 (如 "bip:topics:1.0")
        codes: 标签代码列表
        date_str: 日期字符串，用于 editdetail
    
    Returns:
        ET.Element: 构建好的 codes 元素
    """
    codes_elem = ET.Element('codes')
    codes_elem.set('class', class_name)
    codes_elem.text = '\n  '
    
    for i, code in enumerate(codes):
        code_elem = ET.SubElement(codes_elem, 'code')
        code_elem.set('code', code)
        code_elem.text = '\n    '
        
        editdetail = ET.SubElement(code_elem, 'editdetail')
        editdetail.set('attribution', 'Reuters BIP Coding Group')
        editdetail.set('action', 'confirmed')
        editdetail.set('date', date_str)
        editdetail.tail = '\n  '
        
        if i < len(codes) - 1:
            code_elem.tail = '\n  '
        else:
            code_elem.tail = '\n'
    
    return codes_elem


def update_xml_labels(
    xml_path: Path,
    doc_id: str,
    topics: List[str],
    industries: List[str],
    regions: List[str]
) -> bool:
    """
    更新 XML 文件中的标签
    
    Args:
        xml_path: XML 文件路径
        doc_id: 文档 ID
        topics: 修正后的主题标签列表
        industries: 修正后的行业标签列表
        regions: 修正后的地区标签列表
    
    Returns:
        bool: 是否成功更新
    """
    try:
        # 解析 XML
        tree = ET.parse(str(xml_path))
        root = tree.getroot()
        
        # 获取日期（用于 editdetail）
        date_str = root.get('date', '1996-01-01')
        
        # 找到 metadata 元素
        metadata = root.find('metadata')
        if metadata is None:
            logger.warning(f"[{doc_id}] 未找到 metadata 元素，跳过")
            return False
        
        # 删除现有的 codes 元素
        codes_to_remove = []
        for codes_elem in metadata.findall('codes'):
            class_attr = codes_elem.get('class', '')
            if class_attr in ['bip:topics:1.0', 'bip:industries:1.0', 'bip:countries:1.0']:
                codes_to_remove.append(codes_elem)
        
        for elem in codes_to_remove:
            metadata.remove(elem)
        
        # 找到插入位置（在第一个 dc 元素之前）
        insert_index = 0
        for i, child in enumerate(metadata):
            if child.tag == 'dc':
                insert_index = i
                break
        else:
            insert_index = len(list(metadata))
        
        # 插入新的 codes 元素（按 regions, industries, topics 顺序插入，最终顺序相反）
        if regions:
            regions_elem = build_codes_element('bip:countries:1.0', regions, date_str)
            metadata.insert(insert_index, regions_elem)
        
        if industries:
            industries_elem = build_codes_element('bip:industries:1.0', industries, date_str)
            metadata.insert(insert_index, industries_elem)
        
        if topics:
            topics_elem = build_codes_element('bip:topics:1.0', topics, date_str)
            metadata.insert(insert_index, topics_elem)
        
        # 写回文件
        tree.write(str(xml_path), encoding='iso-8859-1', xml_declaration=True)
        
        return True
        
    except ET.ParseError as e:
        logger.error(f"[{doc_id}] XML 解析错误: {e}")
        return False
    except Exception as e:
        logger.error(f"[{doc_id}] 处理错误: {e}")
        return False


def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("RCV1 -> RCV1-v2 转换工具")
    logger.info("=" * 60)
    
    # ========================================================================
    # Step 1: 加载修正数据
    # ========================================================================
    logger.info("")
    logger.info("Step 1: 加载修正数据")
    logger.info("-" * 40)
    
    valid_ids = load_valid_ids(IDS_FILE)
    topics_map = load_qrels(TOPICS_QRELS)
    industries_map = load_qrels(INDUSTRIES_QRELS)
    regions_map = load_qrels(REGIONS_QRELS)
    
    # ========================================================================
    # Step 2: 扫描并处理 XML 文件
    # ========================================================================
    logger.info("")
    logger.info("Step 2: 扫描并处理 XML 文件")
    logger.info("-" * 40)
    
    # 统计计数器
    total_files = 0
    deleted_files = 0
    updated_files = 0
    update_errors = 0
    
    # 标签覆盖统计
    docs_with_topics = 0
    docs_with_industries = 0
    docs_with_regions = 0
    
    # 获取所有日期文件夹
    date_dirs = sorted(RCV1_DIR.glob('199*'))
    logger.info(f"找到 {len(date_dirs)} 个日期文件夹")
    
    for date_dir in date_dirs:
        if not date_dir.is_dir():
            continue
        
        xml_files = list(date_dir.glob('*.xml'))
        
        for xml_path in xml_files:
            total_files += 1
            
            # 提取文档 ID
            doc_id = extract_doc_id_from_filename(xml_path.name)
            if not doc_id:
                logger.warning(f"无法从文件名提取 ID: {xml_path.name}")
                continue
            
            # 检查是否在有效 ID 列表中
            if doc_id not in valid_ids:
                # 删除无效文件
                try:
                    os.remove(xml_path)
                    deleted_files += 1
                    if deleted_files % 1000 == 0:
                        logger.info(f"已删除 {deleted_files:,} 个无效文件...")
                except OSError as e:
                    logger.error(f"删除文件失败 {xml_path}: {e}")
                continue
            
            # 获取修正后的标签
            topics = topics_map.get(doc_id, [])
            industries = industries_map.get(doc_id, [])
            regions = regions_map.get(doc_id, [])
            
            # 统计标签覆盖
            if topics:
                docs_with_topics += 1
            if industries:
                docs_with_industries += 1
            if regions:
                docs_with_regions += 1
            
            # 更新 XML 文件
            if update_xml_labels(xml_path, doc_id, topics, industries, regions):
                updated_files += 1
                if updated_files % 50000 == 0:
                    logger.info(f"已更新 {updated_files:,} 个文件...")
            else:
                update_errors += 1
        
        # 每处理完一个日期文件夹，打印进度
        if total_files % 100000 == 0:
            logger.info(f"进度: 已扫描 {total_files:,} 个文件，"
                       f"删除 {deleted_files:,}，更新 {updated_files:,}")
    
    # ========================================================================
    # Step 3: 输出统计结果
    # ========================================================================
    logger.info("")
    logger.info("Step 3: 转换完成，统计结果")
    logger.info("=" * 60)
    logger.info(f"扫描文件总数:     {total_files:,}")
    logger.info(f"删除无效文件:     {deleted_files:,}")
    logger.info(f"更新有效文件:     {updated_files:,}")
    logger.info(f"更新失败:         {update_errors:,}")
    logger.info("-" * 40)
    logger.info(f"有 Topics 的文档:     {docs_with_topics:,} ({100*docs_with_topics/max(updated_files,1):.1f}%)")
    logger.info(f"有 Industries 的文档: {docs_with_industries:,} ({100*docs_with_industries/max(updated_files,1):.1f}%)")
    logger.info(f"有 Regions 的文档:    {docs_with_regions:,} ({100*docs_with_regions/max(updated_files,1):.1f}%)")
    logger.info("=" * 60)
    logger.info("转换完成！")


if __name__ == '__main__':
    main()
