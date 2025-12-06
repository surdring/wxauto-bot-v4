#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
清除缓存并运行测试的一键脚本
"""
import os
import sys
import subprocess
from pathlib import Path

def main():
    # 获取脚本所在目录
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    print("="*80)
    print("清除缓存并运行测试")
    print("="*80)
    print()
    
    # 步骤1：清除缓存
    print("[步骤1/2] 清除Python缓存...")
    clear_cache_script = script_dir / 'clear_cache.py'
    result = subprocess.run([sys.executable, str(clear_cache_script)])
    if result.returncode != 0:
        print("❌ 清除缓存失败")
        return 1
    print()
    
    # 步骤2：运行测试
    print("[步骤2/2] 运行测试...")
    test_script = project_root / 'tests' / 'test_phase4_listen_full.py'
    result = subprocess.run([sys.executable, str(test_script)])
    
    return result.returncode

if __name__ == '__main__':
    sys.exit(main())
