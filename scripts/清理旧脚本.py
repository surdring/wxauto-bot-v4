"""
清理旧的测试和探索脚本
保留合并后的工具集
"""
import os
from pathlib import Path

# 脚本目录
SCRIPT_DIR = Path(__file__).parent

# 要删除的旧脚本
OLD_SCRIPTS = [
    # 测试脚本
    '测试会话列表读取.py',
    '测试获取消息.py',
    '测试监听功能.py',
    
    # 探索脚本
    '查找微信窗口.py',
    '探索qt控件结构.py',
    '探索会话列表.py',
    '探索聊天消息列表.py',
    '深入分析ChatMasterView.py',
    '探索左侧列表.py',
    'inspect_wechat.py',
]

def main():
    print("="*70)
    print("清理旧脚本")
    print("="*70)
    
    print("\n即将删除以下文件:")
    existing = []
    for filename in OLD_SCRIPTS:
        filepath = SCRIPT_DIR / filename
        if filepath.exists():
            existing.append(filename)
            print(f"  - {filename}")
    
    if not existing:
        print("\n✅ 没有需要删除的文件")
        return
    
    print(f"\n共 {len(existing)} 个文件")
    confirm = input("\n确认删除? (yes/no): ").strip().lower()
    
    if confirm != 'yes':
        print("\n❌ 已取消")
        return
    
    deleted = 0
    for filename in existing:
        filepath = SCRIPT_DIR / filename
        try:
            filepath.unlink()
            print(f"✅ 已删除: {filename}")
            deleted += 1
        except Exception as e:
            print(f"❌ 删除失败 {filename}: {e}")
    
    print(f"\n✅ 成功删除 {deleted} 个文件")
    
    print("\n保留的文件:")
    print("  - 测试工具集.py (主要测试工具)")
    print("  - 探索工具集.py (主要探索工具)")
    print("  - 启动微信_启用可访问性.py (独立工具)")
    print("  - 快速测试.bat (可选)")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ 已取消")
