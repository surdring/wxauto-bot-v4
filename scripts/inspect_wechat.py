#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
微信控件深度检查工具
用于探索微信窗口的完整控件结构
"""
import uiautomation as auto
import json
from datetime import datetime

def print_control_detailed(control, indent=0):
    """打印控件的详细信息"""
    prefix = "  " * indent
    try:
        info = {
            'type': control.ControlTypeName,
            'class': control.ClassName,
            'name': control.Name,
            'id': control.AutomationId,
            'rect': control.BoundingRectangle,
            'visible': getattr(control, 'IsVisible', None),
            'enabled': getattr(control, 'IsEnabled', None),
        }
        
        # 过滤空值
        display_parts = []
        if info['type']:
            display_parts.append(f"[{info['type']}]")
        if info['class']:
            display_parts.append(info['class'])
        
        print(f"{prefix}├─ {' '.join(display_parts)}")
        
        if info['name'] and info['name'] not in ['Weixin', info['class']]:
            print(f"{prefix}│  Name: {info['name'][:80]}")
        if info['id']:
            print(f"{prefix}│  ID: {info['id']}")
        if info['rect']:
            r = info['rect']
            print(f"{prefix}│  Rect: ({r.left},{r.top}) {r.right-r.left}x{r.bottom-r.top}")
        
        return info
    except Exception as e:
        print(f"{prefix}├─ [ERROR] {e}")
        return None

def traverse_tree(control, max_depth=15, current_depth=0, results=None):
    """递归遍历控件树"""
    if results is None:
        results = []
    
    if current_depth > max_depth:
        return results
    
    info = print_control_detailed(control, current_depth)
    if info:
        info['depth'] = current_depth
        results.append(info)
    
    try:
        children = control.GetChildren()
        for child in children:
            traverse_tree(child, max_depth, current_depth + 1, results)
    except:
        pass
    
    return results

def find_by_class_name(control, target_class, max_depth=15, results=None):
    """按ClassName查找控件"""
    if results is None:
        results = []
    
    if max_depth < 0:
        return results
    
    try:
        if control.ClassName and target_class.lower() in control.ClassName.lower():
            results.append({
                'control': control,
                'type': control.ControlTypeName,
                'class': control.ClassName,
                'name': control.Name,
                'id': control.AutomationId,
                'rect': control.BoundingRectangle
            })
        
        for child in control.GetChildren():
            find_by_class_name(child, target_class, max_depth - 1, results)
    except:
        pass
    
    return results

def find_by_automation_id(control, max_depth=15, results=None):
    """查找所有有AutomationId的控件"""
    if results is None:
        results = []
    
    if max_depth < 0:
        return results
    
    try:
        if control.AutomationId:
            results.append({
                'control': control,
                'type': control.ControlTypeName,
                'class': control.ClassName,
                'name': control.Name,
                'id': control.AutomationId,
            })
        
        for child in control.GetChildren():
            find_by_automation_id(child, max_depth - 1, results)
    except:
        pass
    
    return results

def main():
    print("="*70)
    print("微信控件深度检查工具")
    print("="*70 + "\n")
    
    # 查找所有微信窗口（包括非活动的）
    print("🔍 正在查找所有微信窗口...\n")
    
    wechat_windows = []
    for window in auto.GetRootControl().GetChildren():
        try:
            name = window.Name
            class_name = window.ClassName
            
            if name and ("微信" in name or "WeChat" in name):
                if "Windsurf" not in name and "wxauto" not in name:
                    rect = window.BoundingRectangle
                    wechat_windows.append({
                        'window': window,
                        'name': name,
                        'class': class_name,
                        'size': f"{rect.right-rect.left}x{rect.bottom-rect.top}",
                        'handle': window.NativeWindowHandle
                    })
                    print(f"✅ 找到窗口 #{len(wechat_windows)}: {name}")
                    print(f"   类名: {class_name}")
                    print(f"   大小: {rect.right-rect.left}x{rect.bottom-rect.top}")
                    print(f"   句柄: {window.NativeWindowHandle}")
                    
                    # 检查是否是mmui窗口
                    if "mmui" in class_name:
                        print(f"   🌟 这是mmui窗口！\n")
                    else:
                        print()
        except:
            pass
    
    if not wechat_windows:
        print("❌ 未找到微信窗口")
        return
    
    # 优先选择mmui窗口
    mmui_window = None
    for win in wechat_windows:
        if "mmui" in win['class']:
            mmui_window = win
            break
    
    if mmui_window:
        print(f"🌟 优先使用mmui窗口: {mmui_window['name']} ({mmui_window['size']})\n")
        window = mmui_window['window']
    else:
        print(f"⚠️ 未找到mmui窗口，使用第一个窗口\n")
        window = wechat_windows[0]['window']
    
    # 菜单选择
    while True:
        print("\n" + "="*70)
        print("请选择检查项:")
        print("  1. 显示完整控件树（深度15）")
        print("  2. 查找mmui控件")
        print("  3. 查找所有有AutomationId的控件")
        print("  4. 查找会话列表控件（XTableView）")
        print("  5. 查找消息列表控件（RecyclerListView）")
        print("  6. 导出JSON报告")
        print("  0. 退出")
        print("="*70)
        
        choice = input("\n请选择 [0-6]: ").strip()
        
        if choice == '0':
            print("\n再见！")
            break
        
        elif choice == '1':
            print("\n" + "="*70)
            print("完整控件树（深度15）")
            print("="*70 + "\n")
            
            results = traverse_tree(window, max_depth=15)
            print(f"\n共找到 {len(results)} 个控件")
        
        elif choice == '2':
            print("\n" + "="*70)
            print("查找mmui控件")
            print("="*70 + "\n")
            
            mmui_controls = find_by_class_name(window, 'mmui', max_depth=15)
            
            if mmui_controls:
                print(f"找到 {len(mmui_controls)} 个mmui控件:\n")
                for i, ctrl in enumerate(mmui_controls, 1):
                    print(f"{i}. [{ctrl['type']}] {ctrl['class']}")
                    if ctrl['name']:
                        print(f"   Name: {ctrl['name'][:60]}")
                    if ctrl['id']:
                        print(f"   ID: {ctrl['id']}")
                    if ctrl['rect']:
                        r = ctrl['rect']
                        print(f"   Rect: ({r.left},{r.top}) {r.right-r.left}x{r.bottom-r.top}")
                    print()
            else:
                print("❌ 未找到mmui控件")
        
        elif choice == '3':
            print("\n" + "="*70)
            print("查找所有有AutomationId的控件")
            print("="*70 + "\n")
            
            id_controls = find_by_automation_id(window, max_depth=15)
            
            if id_controls:
                print(f"找到 {len(id_controls)} 个有ID的控件:\n")
                for i, ctrl in enumerate(id_controls, 1):
                    print(f"{i}. ID: {ctrl['id']}")
                    print(f"   Type: {ctrl['type']}")
                    print(f"   Class: {ctrl['class']}")
                    if ctrl['name']:
                        print(f"   Name: {ctrl['name'][:60]}")
                    print()
            else:
                print("❌ 未找到有ID的控件")
        
        elif choice == '4':
            print("\n" + "="*70)
            print("查找会话列表控件")
            print("="*70 + "\n")
            
            # 方法1: 通过AutomationId
            session_list = window.Control(searchDepth=15, AutomationId="session_list")
            if session_list.Exists(maxSearchSeconds=1):
                print("✅ 通过ID找到: session_list")
                print(f"   Type: {session_list.ControlTypeName}")
                print(f"   Class: {session_list.ClassName}")
                print(f"   Rect: {session_list.BoundingRectangle}")
                
                # 列出子控件
                try:
                    children = session_list.GetChildren()
                    print(f"\n   共有 {len(children)} 个子控件:")
                    for i, child in enumerate(children[:10], 1):
                        print(f"   {i}. [{child.ControlTypeName}] {child.ClassName}")
                        if child.Name:
                            print(f"      Name: {child.Name[:60]}")
                except:
                    print("   无法获取子控件")
            else:
                # 方法2: 通过ClassName
                xtable = find_by_class_name(window, 'XTableView', max_depth=15)
                if xtable:
                    print(f"✅ 找到 {len(xtable)} 个XTableView控件")
                    for ctrl in xtable:
                        print(f"   Class: {ctrl['class']}")
                        print(f"   ID: {ctrl['id']}")
                else:
                    print("❌ 未找到会话列表控件")
        
        elif choice == '5':
            print("\n" + "="*70)
            print("查找消息列表控件")
            print("="*70 + "\n")
            
            # 方法1: 通过AutomationId
            message_list = window.Control(searchDepth=15, AutomationId="chat_message_list")
            if message_list.Exists(maxSearchSeconds=1):
                print("✅ 通过ID找到: chat_message_list")
                print(f"   Type: {message_list.ControlTypeName}")
                print(f"   Class: {message_list.ClassName}")
                print(f"   Rect: {message_list.BoundingRectangle}")
                
                # 列出子控件
                try:
                    children = message_list.GetChildren()
                    print(f"\n   共有 {len(children)} 个消息项:")
                    for i, child in enumerate(children[-5:], 1):
                        print(f"   {i}. [{child.ControlTypeName}] {child.ClassName}")
                        if child.Name:
                            print(f"      Name: {child.Name[:80]}")
                except:
                    print("   无法获取子控件")
            else:
                # 方法2: 通过ClassName
                recycler = find_by_class_name(window, 'RecyclerListView', max_depth=15)
                if recycler:
                    print(f"✅ 找到 {len(recycler)} 个RecyclerListView控件")
                    for ctrl in recycler:
                        print(f"   Class: {ctrl['class']}")
                        print(f"   ID: {ctrl['id']}")
                else:
                    print("❌ 未找到消息列表控件")
                    print("\n提示: 请先打开一个聊天窗口")
        
        elif choice == '6':
            print("\n" + "="*70)
            print("导出JSON报告")
            print("="*70 + "\n")
            
            results = traverse_tree(window, max_depth=15)
            
            # 转换为可JSON序列化的格式
            json_results = []
            for item in results:
                json_item = {
                    'depth': item['depth'],
                    'type': item['type'],
                    'class': item['class'],
                    'name': item['name'],
                    'id': item['id'],
                }
                if item['rect']:
                    r = item['rect']
                    json_item['rect'] = {
                        'left': r.left,
                        'top': r.top,
                        'width': r.right - r.left,
                        'height': r.bottom - r.top
                    }
                json_results.append(json_item)
            
            filename = f"../report/wechat_ui_structure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(json_results, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 报告已保存: {filename}")
            print(f"   共记录 {len(json_results)} 个控件")
        
        input("\n按回车继续...")

if __name__ == "__main__":
    main()
