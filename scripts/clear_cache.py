#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
清除项目所有Python缓存
用于强制重新加载代码修改
"""
import os
import shutil
from pathlib import Path

def clear_python_cache(root_dir):
    """清除指定目录下的所有Python缓存"""
    root_path = Path(root_dir)
    
    pycache_count = 0
    pyc_count = 0
    
    # 删除所有 __pycache__ 目录
    for pycache_dir in root_path.rglob('__pycache__'):
        try:
            shutil.rmtree(pycache_dir)
            pycache_count += 1
            print(f"✅ 已删除: {pycache_dir}")
        except Exception as e:
            print(f"❌ 删除失败: {pycache_dir} - {e}")
    
    # 删除所有 .pyc 文件
    for pyc_file in root_path.rglob('*.pyc'):
        try:
            pyc_file.unlink()
            pyc_count += 1
            print(f"✅ 已删除: {pyc_file}")
        except Exception as e:
            print(f"❌ 删除失败: {pyc_file} - {e}")
    
    print("\n" + "="*80)
    print(f"清理完成！")
    print(f"  - 删除 __pycache__ 目录: {pycache_count} 个")
    print(f"  - 删除 .pyc 文件: {pyc_count} 个")
    print("="*80)

if __name__ == '__main__':
    # 获取项目根目录
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    print("="*80)
    print("开始清除Python缓存...")
    print(f"项目根目录: {project_root}")
    print("="*80 + "\n")
    
    clear_python_cache(project_root)
