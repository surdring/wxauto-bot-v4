"""
整理项目文件
- 移动测试/探索脚本到 scripts/
- 移动文档到 report/
- 删除无用文件
"""
import os
import shutil
from pathlib import Path

# 项目根目录
ROOT = Path(__file__).parent

# 要移动到 scripts/ 的文件
SCRIPTS_TO_MOVE = [
    # 测试脚本
    '测试会话列表读取.py',
    '测试获取消息.py',
    '测试监听功能.py',
    '快速测试.bat',
    
    # 探索脚本
    '查找微信窗口.py',
    '启动微信_启用可访问性.py',
    '深入分析ChatMasterView.py',
    '探索会话列表.py',
    '探索聊天消息列表.py',
    '探索左侧列表.py',
    '探索qt控件结构.py',
    'inspect_wechat.py',
]

# 要移动到 report/ 的文件
REPORTS_TO_MOVE = [
    '图片转发流程说明.md',
    '新版微信UI结构分析报告.md',
    '实现计划_微信4.x适配.md',
    '微信4.1.2项目改造完整方案.md',
    '使用Inspect查看控件.md',
    '使用说明-重要.md',
]

# 要删除的文件（旧的、无用的）
FILES_TO_DELETE = [
    'wechat_bot.log',  # 旧日志
    'log.txt',  # 旧日志
    '@AutomationLog.txt',  # 自动化日志
    'wechat_qt_adapter.py',  # 旧适配器
    'wechat_universal_adapter.py',  # 旧适配器
    'wechat_auto_bot_env_v3.py',  # 旧版本
    '项目导航-README.md',  # 与README.md重复
    '运行脚本',  # 旧脚本
]

# 要删除的目录（旧的）
DIRS_TO_DELETE = [
    'wxauto-old',  # 旧版wxauto
    'wxauto文件',
    'wxauto文件下载',
    '.specstory',
]

def move_files_to_dir(files, target_dir):
    """移动文件到目标目录"""
    target = ROOT / target_dir
    target.mkdir(exist_ok=True)
    
    moved = []
    not_found = []
    
    for filename in files:
        src = ROOT / filename
        if src.exists():
            dst = target / filename
            print(f"移动: {filename} -> {target_dir}/")
            try:
                shutil.move(str(src), str(dst))
                moved.append(filename)
            except Exception as e:
                print(f"  ❌ 失败: {e}")
        else:
            not_found.append(filename)
    
    return moved, not_found

def delete_files(files):
    """删除文件"""
    deleted = []
    not_found = []
    
    for filename in files:
        path = ROOT / filename
        if path.exists():
            print(f"删除: {filename}")
            try:
                if path.is_file():
                    path.unlink()
                    deleted.append(filename)
                elif path.is_dir():
                    shutil.rmtree(path)
                    deleted.append(filename)
            except Exception as e:
                print(f"  ❌ 失败: {e}")
        else:
            not_found.append(filename)
    
    return deleted, not_found

def main():
    print("="*70)
    print("整理项目文件")
    print("="*70)
    
    # 1. 移动脚本到 scripts/
    print("\n" + "="*70)
    print("步骤1: 移动脚本到 scripts/")
    print("="*70 + "\n")
    
    moved, not_found = move_files_to_dir(SCRIPTS_TO_MOVE, 'scripts')
    print(f"\n✅ 成功移动 {len(moved)} 个文件")
    if not_found:
        print(f"⚠️  未找到 {len(not_found)} 个文件: {', '.join(not_found[:3])}")
    
    # 2. 移动文档到 report/
    print("\n" + "="*70)
    print("步骤2: 移动文档到 report/")
    print("="*70 + "\n")
    
    moved, not_found = move_files_to_dir(REPORTS_TO_MOVE, 'report')
    print(f"\n✅ 成功移动 {len(moved)} 个文件")
    if not_found:
        print(f"⚠️  未找到 {len(not_found)} 个文件: {', '.join(not_found[:3])}")
    
    # 3. 删除无用文件
    print("\n" + "="*70)
    print("步骤3: 删除无用文件")
    print("="*70 + "\n")
    
    print("⚠️  即将删除以下文件，按回车确认...")
    for f in FILES_TO_DELETE + DIRS_TO_DELETE:
        if (ROOT / f).exists():
            print(f"  - {f}")
    
    input("\n按回车继续，或 Ctrl+C 取消...")
    
    deleted, not_found = delete_files(FILES_TO_DELETE + DIRS_TO_DELETE)
    print(f"\n✅ 成功删除 {len(deleted)} 个文件/目录")
    
    # 4. 创建 scripts/README.md
    print("\n" + "="*70)
    print("步骤4: 创建说明文档")
    print("="*70 + "\n")
    
    scripts_readme = ROOT / 'scripts' / 'README.md'
    scripts_readme.write_text("""# 脚本目录

## 测试脚本
- `测试会话列表读取.py` - 测试GetSessionList()功能
- `测试获取消息.py` - 测试GetAllMessage()和GetNewMessage()
- `测试监听功能.py` - 测试完整的监听+自动回复
- `快速测试.bat` - 快速启动测试脚本

## 探索脚本
- `查找微信窗口.py` - 查找微信窗口类名
- `探索qt控件结构.py` - 探索控件树结构
- `探索会话列表.py` - 探索会话列表控件
- `探索聊天消息列表.py` - 探索消息列表控件
- `深入分析ChatMasterView.py` - 深入分析会话列表区域
- `探索左侧列表.py` - 探索左侧列表区域（截图方案）
- `inspect_wechat.py` - 深度控件分析工具

## 工具脚本
- `启动微信_启用可访问性.py` - 以可访问性模式启动微信
""", encoding='utf-8')
    print("✅ 创建 scripts/README.md")
    
    # 5. 更新根目录 README.md
    print("\n" + "="*70)
    print("完成！")
    print("="*70)
    print("\n项目文件已整理：")
    print(f"  📁 scripts/   - {len(SCRIPTS_TO_MOVE)} 个脚本")
    print(f"  📁 report/    - {len(REPORTS_TO_MOVE)} 个文档")
    print(f"  🗑️  已删除    - {len(deleted)} 个旧文件")
    print("\n请检查整理结果，确认无误后可以提交。")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ 操作已取消")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
