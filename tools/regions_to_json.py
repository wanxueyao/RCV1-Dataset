#!/usr/bin/env python3
"""
regions_to_json.py - 将 region_codes.txt 转换为 JSON 格式

输入: rcv1_appendix/regions/region_codes.txt
输出: regions.json

格式说明:
- 输入格式: CODE\tDESCRIPTION (Tab 分隔，有分号注释行)
- 输出格式: 扁平 JSON，使用 description 作为键名
"""

import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
INPUT_FILE = ROOT / 'rcv1_appendix' / 'regions' / 'region_codes.txt'
OUTPUT_FILE = ROOT / 'regions.json'


def parse_region_codes(filepath: Path) -> dict:
    """
    解析 region_codes.txt 文件
    
    Returns:
        Dict[description -> {}]
    """
    regions = {}
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # 跳过空行和注释行
            if not line or line.startswith(';'):
                continue
            
            # 按 Tab 分隔
            parts = line.split('\t')
            if len(parts) >= 2:
                code = parts[0].strip()
                description = parts[1].strip()
                if description:
                    regions[description] = {}
    
    print(f"解析完成: {len(regions)} 个地区")
    return regions


def main():
    print("=" * 50)
    print("Region 代码转换工具")
    print("=" * 50)
    
    print(f"\n输入文件: {INPUT_FILE}")
    print(f"输出文件: {OUTPUT_FILE}")
    
    # 解析输入文件
    regions = parse_region_codes(INPUT_FILE)
    
    # 输出 JSON
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(regions, f, indent=4, ensure_ascii=False)
    
    print(f"\n转换完成! 输出到: {OUTPUT_FILE}")
    print(f"前 5 个地区: {list(regions.keys())[:5]}")


if __name__ == '__main__':
    main()
