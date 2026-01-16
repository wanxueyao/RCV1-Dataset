#!/usr/bin/env python3
"""
topics_to_json.py - 将 rcv1.topics.hier.orig.txt 转换为 JSON 格式

输入: rcv1_appendix/topics/rcv1.topics.hier.orig.txt
输出: topics.json

格式说明:
- 输入格式: parent: X    child: Y    child-description: Z
- 输出格式: 嵌套 JSON，使用 description 作为键名
"""

import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).parent.parent
INPUT_FILE = ROOT / 'rcv1_appendix' / 'topics' / 'rcv1.topics.hier.orig.txt'
OUTPUT_FILE = ROOT / 'topics.json'


def parse_hierarchy_file(filepath: Path) -> tuple:
    """
    解析层级关系文件
    
    Returns:
        parent_map: Dict[child_code -> parent_code]
        desc_map: Dict[code -> description]
    """
    parent_map = {}  # child -> parent
    desc_map = {}    # code -> description
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            # 解析格式: parent: X    child: Y    child-description: Z
            parts = line.split('    ')
            if len(parts) < 3:
                continue
            
            parent_part = parts[0].strip()
            child_part = parts[1].strip()
            desc_part = parts[2].strip()
            
            # 提取值
            parent = parent_part.replace('parent:', '').strip()
            child = child_part.replace('child:', '').strip()
            desc = desc_part.replace('child-description:', '').strip()
            
            if parent == 'None':
                parent = None
            
            parent_map[child] = parent
            desc_map[child] = desc
    
    print(f"解析完成: {len(parent_map)} 个节点")
    return parent_map, desc_map


def build_tree(parent_map: dict, desc_map: dict) -> dict:
    """
    根据父子关系构建嵌套树结构
    
    Returns:
        嵌套字典，使用 description 作为键
    """
    # 找到所有子节点
    children_map = defaultdict(list)
    for child, parent in parent_map.items():
        children_map[parent].append(child)
    
    def build_subtree(node_code: str) -> dict:
        """递归构建子树"""
        result = {}
        for child_code in children_map.get(node_code, []):
            child_desc = desc_map.get(child_code, child_code)
            result[child_desc] = build_subtree(child_code)
        return result
    
    # 从 Root 的子节点开始构建（不包含 Root 本身）
    tree = {}
    for root_child in children_map.get('Root', []):
        root_child_desc = desc_map.get(root_child, root_child)
        tree[root_child_desc] = build_subtree(root_child)
    
    return tree


def main():
    print("=" * 50)
    print("Topics 层级结构转换工具")
    print("=" * 50)
    
    print(f"\n输入文件: {INPUT_FILE}")
    print(f"输出文件: {OUTPUT_FILE}")
    
    # 解析输入文件
    parent_map, desc_map = parse_hierarchy_file(INPUT_FILE)
    
    # 构建树结构
    tree = build_tree(parent_map, desc_map)
    
    # 输出 JSON
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(tree, f, indent=4, ensure_ascii=False)
    
    print(f"\n转换完成! 输出到: {OUTPUT_FILE}")
    print(f"顶层类别: {list(tree.keys())}")


if __name__ == '__main__':
    main()
