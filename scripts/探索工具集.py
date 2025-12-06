"""
微信4.x探索工具集
整合所有探索功能到一个脚本
"""
import uiautomation as auto
import logging
from datetime import datetime
import os

# 配置日志
os.makedirs('../logs', exist_ok=True)
log_filename = f"../logs/explore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logging.getLogger().handlers[1].setLevel(logging.WARNING)

def find_wechat_window():
    """探索1：查找微信窗口"""
    print("\n" + "="*70)
    print("探索：查找所有微信相关窗口（包括后台和隐藏）")
    print("="*70 + "\n")
    
    print("搜索所有窗口...\n")
    
    wechat_windows = []
    all_windows = []
    
    # 方法1: 遍历所有顶层窗口
    for window in auto.GetRootControl().GetChildren():
        try:
            name = window.Name
            class_name = window.ClassName
            
            all_windows.append((name, class_name))
            
            # 检查是否是微信相关窗口（放宽条件）
            is_wechat = False
            if name and ('微信' in name or 'WeChat' in name.lower() or 'Weixin' in name):
                is_wechat = True
            if class_name and ('mmui' in class_name or 'WeChat' in class_name or 'Qt515' in class_name):
                is_wechat = True
            
            if is_wechat:
                rect = window.BoundingRectangle
                try:
                    visible = window.IsVisible
                except:
                    visible = 'unknown'
                
                wechat_windows.append({
                    'name': name,
                    'class_name': class_name,
                    'handle': window.NativeWindowHandle,
                    'rect': rect,
                    'visible': visible,
                    'control': window
                })
        except:
            pass
    
    print(f"总共扫描了 {len(all_windows)} 个顶层窗口")
    
    if not wechat_windows:
        print("❌ 未找到微信相关窗口")
        print("提示：请确保微信已启动")
        return
    
    print(f"找到 {len(wechat_windows)} 个微信相关窗口:\n")
    
    for i, win in enumerate(wechat_windows, 1):
        print(f"{i}. 标题: {win['name']}")
        print(f"   类名: {win['class_name']}")
        print(f"   句柄: {win['handle']}")
        print(f"   位置: ({win['rect'].left}, {win['rect'].top}) 大小: {win['rect'].right-win['rect'].left}x{win['rect'].bottom-win['rect'].top}")
        print(f"   可见: {win['visible']}")
        
        # 判断版本
        if 'mmui' in win['class_name']:
            print(f"   🎯 版本: 微信4.x (mmui框架)")
        elif 'WeChatMainWndForPC' in win['class_name']:
            print(f"   版本: 微信3.x (新版)")
        elif 'Qt' in win['class_name']:
            print(f"   版本: 微信3.x (Qt版本)")
        print()

def explore_window_structure(max_depth=3):
    """探索2：控件树结构"""
    print("\n" + "="*70)
    print(f"探索：控件树结构（深度{max_depth}）")
    print("="*70 + "\n")
    
    # 查找所有微信窗口（主窗口+独立聊天窗口）
    windows = []
    
    # 主窗口
    for class_name in ["mmui::MainWindow", "Qt51514QWindowIcon", "WeChatMainWndForPC"]:
        window = auto.WindowControl(ClassName=class_name, searchDepth=1)
        if window.Exists(maxSearchSeconds=1):
            windows.append(('主窗口', window))
            break
    
    # 独立聊天窗口
    for window in auto.GetRootControl().GetChildren():
        try:
            if window.ClassName == "mmui::ChatSingleWindow":
                windows.append(('独立聊天窗口', window))
        except:
            pass
    
    if not windows:
        print("❌ 未找到任何微信窗口")
        return
    
    # 让用户选择要探索的窗口
    print("找到以下微信窗口:\n")
    for i, (win_type, win) in enumerate(windows, 1):
        print(f"{i}. {win_type}: {win.Name} (ClassName: {win.ClassName})")
    
    choice = input(f"\n请选择要探索的窗口 [1-{len(windows)}，0=全部]: ")
    
    selected_windows = []
    if choice == '0':
        selected_windows = windows
    else:
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(windows):
                selected_windows = [windows[idx]]
        except:
            pass
    
    if not selected_windows:
        print("无效选择")
        return
    
    def traverse(control, level=0):
        if level > max_depth:
            return
        
        indent = "  " * level
        try:
            name = control.Name or "(无名称)"
            class_name = control.ClassName or "(无类名)"
            control_type = control.ControlTypeName
            
            print(f"{indent}├─ [{control_type}] {class_name}")
            if name != "(无名称)" and len(name) > 0:
                print(f"{indent}│  {name[:60]}")
            
            for child in control.GetChildren():
                traverse(child, level + 1)
        except:
            pass
    
    # 遍历所有选中的窗口
    for win_type, window in selected_windows:
        print(f"\n{'='*70}")
        print(f"探索：{win_type} - {window.Name}")
        print(f"{'='*70}\n")
        traverse(window)

def explore_session_list():
    """探索3：会话列表"""
    print("\n" + "="*70)
    print("探索：会话列表")
    print("="*70 + "\n")
    
    # 尝试查找微信窗口
    window = None
    for class_name in ["mmui::MainWindow", "Qt51514QWindowIcon", "WeChatMainWndForPC"]:
        window = auto.WindowControl(ClassName=class_name, searchDepth=1)
        if window.Exists(maxSearchSeconds=1):
            print(f"✅ 找到微信窗口: {class_name}")
            break
    
    if not window or not window.Exists():
        print("❌ 未找到微信窗口")
        return
    
    # 查找会话列表
    def find_control(parent, class_name, depth=0, max_depth=15):
        if depth > max_depth:
            return None
        try:
            if parent.ClassName == class_name:
                return parent
            for child in parent.GetChildren():
                result = find_control(child, class_name, depth + 1, max_depth)
                if result:
                    return result
        except:
            pass
        return None
    
    session_list = find_control(window, "mmui::XTableView")
    
    if not session_list:
        print("❌ 未找到会话列表控件")
        return
    
    print("✅ 找到会话列表控件")
    print(f"ID: {session_list.AutomationId}")
    print(f"名称: {session_list.Name}\n")
    
    print("会话列表项:")
    for i, child in enumerate(session_list.GetChildren(), 1):
        if child.ClassName == "mmui::ChatSessionCell":
            name = child.Name or "(无名称)"
            session_id = child.AutomationId or "(无ID)"
            print(f"{i}. {name[:60]}")
            print(f"   ID: {session_id}\n")

def explore_message_list():
    """探索4：消息列表"""
    print("\n" + "="*70)
    print("探索：消息列表")
    print("="*70 + "\n")
    
    # 尝试查找微信窗口
    window = None
    for class_name in ["mmui::MainWindow", "Qt51514QWindowIcon", "WeChatMainWndForPC"]:
        window = auto.WindowControl(ClassName=class_name, searchDepth=1)
        if window.Exists(maxSearchSeconds=1):
            print(f"✅ 找到微信窗口: {class_name}")
            break
    
    if not window or not window.Exists():
        print("❌ 未找到微信窗口")
        return
    
    # 查找消息列表
    def find_control(parent, class_name, auto_id=None, depth=0, max_depth=15):
        if depth > max_depth:
            return None
        try:
            if parent.ClassName == class_name:
                if auto_id is None or parent.AutomationId == auto_id:
                    return parent
            for child in parent.GetChildren():
                result = find_control(child, class_name, auto_id, depth + 1, max_depth)
                if result:
                    return result
        except:
            pass
        return None
    
    message_list = find_control(window, "mmui::RecyclerListView", "chat_message_list")
    
    if not message_list:
        print("❌ 未找到消息列表控件")
        print("提示：请先打开一个聊天窗口")
        return
    
    print("✅ 找到消息列表控件")
    print(f"ID: {message_list.AutomationId}")
    print(f"名称: {message_list.Name}\n")
    
    print("消息列表项（最后5条）:")
    items = list(message_list.GetChildren())
    for i, item in enumerate(items[-5:], 1):
        class_name = item.ClassName
        name = item.Name or "(无名称)"
        print(f"{i}. [{class_name}]")
        print(f"   {name[:80]}\n")

def search_controls_by_type(control_type):
    """探索5：按类型搜索控件"""
    print("\n" + "="*70)
    print(f"探索：搜索 {control_type} 类型的控件")
    print("="*70 + "\n")
    
    # 尝试查找微信窗口
    window = None
    for class_name in ["mmui::MainWindow", "Qt51514QWindowIcon", "WeChatMainWndForPC"]:
        window = auto.WindowControl(ClassName=class_name, searchDepth=1)
        if window.Exists(maxSearchSeconds=1):
            print(f"✅ 找到微信窗口: {class_name}\n")
            break
    
    if not window or not window.Exists():
        print("❌ 未找到微信窗口")
        return
    
    found = []
    
    def find_by_type(ctrl, target_type, found_list, depth=0):
        if depth > 15:
            return
        try:
            if ctrl.ControlTypeName == target_type:
                found_list.append(ctrl)
            for child in ctrl.GetChildren():
                find_by_type(child, target_type, found_list, depth + 1)
        except:
            pass
    
    find_by_type(window, control_type, found)
    
    if found:
        print(f"✅ 找到 {len(found)} 个 {control_type}\n")
        for i, ctrl in enumerate(found[:10], 1):
            try:
                name = ctrl.Name or "(无名称)"
                class_name = ctrl.ClassName or "(无类名)"
                rect = ctrl.BoundingRectangle
                print(f"{i}. {class_name}")
                if name != "(无名称)":
                    print(f"   名称: {name[:60]}")
                print(f"   位置: ({rect.left},{rect.top})\n")
            except:
                pass
    else:
        print(f"❌ 未找到 {control_type}")

def show_menu():
    """显示菜单"""
    print("\n" + "="*70)
    print("微信4.x探索工具集")
    print("="*70)
    print("\n请选择探索项:")
    print("  1. 查找微信窗口")
    print("  2. 控件树结构 (深度3)")
    print("  3. 控件树结构 (深度8)")
    print("  4. 会话列表 (ChatMasterView)")
    print("  5. 消息列表 (ChatDetailView)")
    print("  6. 搜索ListControl")
    print("  7. 搜索TextControl")
    print("  8. 搜索EditControl")
    print("  0. 退出")
    print()

def main():
    """主函数"""
    print(f"详细日志: {log_filename}")
    print("\n⚠️  请确保:")
    print("1. 微信已登录")
    print("2. 打开了一些聊天窗口")
    
    while True:
        show_menu()
        choice = input("请选择 [0-8]: ").strip()
        
        try:
            if choice == '0':
                print("\n退出探索")
                break
            elif choice == '1':
                find_wechat_window()
            elif choice == '2':
                explore_window_structure(max_depth=3)
            elif choice == '3':
                explore_window_structure(max_depth=8)
            elif choice == '4':
                explore_session_list()
            elif choice == '5':
                explore_message_list()
            elif choice == '6':
                search_controls_by_type('ListControl')
            elif choice == '7':
                search_controls_by_type('TextControl')
            elif choice == '8':
                search_controls_by_type('EditControl')
            else:
                print("❌ 无效选择")
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            import traceback
            traceback.print_exc()
        
        input("\n按回车返回菜单...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n退出")
