#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
深度探索微信窗口 - 显示所有控件的详细信息
"""
import uiautomation as auto

def print_control_info(control, indent=0):
    """打印控件信息"""
    prefix = "  " * indent
    try:
        name = control.Name or "(无名称)"
        class_name = control.ClassName or "(无类名)"
        control_type = control.ControlTypeName or "(无类型)"
        auto_id = control.AutomationId or "(无ID)"
        
        print(f"{prefix}├─ [{control_type}] {class_name}")
        if name != "(无名称)" and name != class_name and name != "Weixin":
            print(f"{prefix}│  Name: {name[:60]}")
        if auto_id != "(无ID)":
            print(f"{prefix}│  ID: {auto_id}")
    except:
        print(f"{prefix}├─ [ERROR] 无法读取控件信息")

def explore_control_tree(control, max_depth=5, current_depth=0):
    """递归探索控件树"""
    if current_depth > max_depth:
        return
    
    print_control_info(control, current_depth)
    
    try:
        children = control.GetChildren()
        for child in children:
            explore_control_tree(child, max_depth, current_depth + 1)
    except:
        pass

def find_interesting_controls(control, results=None, depth=0, max_depth=15):
    """查找有趣的控件（有AutomationId、有Name或非Pane的）"""
    if results is None:
        results = []
    
    if depth > max_depth:
        return results
    
    try:
        # 检查是否是有趣的控件
        is_interesting = False
        
        # 有AutomationId
        if control.AutomationId and control.AutomationId != "":
            is_interesting = True
        
        # 有Name且不是"Weixin"
        if control.Name and control.Name != "Weixin" and control.Name != "微信":
            is_interesting = True
        
        # 不是PaneControl
        if control.ControlTypeName != "PaneControl":
            is_interesting = True
        
        if is_interesting:
            results.append({
                'control': control,
                'depth': depth,
                'type': control.ControlTypeName,
                'class': control.ClassName,
                'name': control.Name,
                'id': control.AutomationId
            })
        
        # 继续遍历子控件
        for child in control.GetChildren():
            find_interesting_controls(child, results, depth + 1, max_depth)
    except:
        pass
    
    return results

def main():
    print("="*70)
    print("深度探索微信窗口")
    print("="*70 + "\n")
    
    # 查找微信窗口
    print("正在查找微信窗口...\n")
    
    wechat_windows = []
    for window in auto.GetRootControl().GetChildren():
        try:
            name = window.Name
            class_name = window.ClassName
            
            if name and ("微信" in name or "WeChat" in name):
                wechat_windows.append({
                    'window': window,
                    'name': name,
                    'class': class_name
                })
                print(f"找到窗口: {name}")
                print(f"  类名: {class_name}\n")
        except:
            pass
    
    if not wechat_windows:
        print("❌ 未找到微信窗口")
        return
    
    # 使用第一个微信窗口（非IDE窗口）
    wechat_window = None
    for win in wechat_windows:
        if "Windsurf" not in win['name'] and "wxauto" not in win['name']:
            wechat_window = win['window']
            break
    
    if not wechat_window:
        wechat_window = wechat_windows[0]['window']
    
    print("\n" + "="*70)
    print("方案1: 显示控件树（深度10）")
    print("="*70 + "\n")
    
    explore_control_tree(wechat_window, max_depth=10)
    
    print("\n\n" + "="*70)
    print("方案2: 查找所有有趣的控件")
    print("="*70 + "\n")
    
    interesting = find_interesting_controls(wechat_window, max_depth=15)
    
    if interesting:
        print(f"找到 {len(interesting)} 个有趣的控件:\n")
        for i, ctrl_info in enumerate(interesting[:50], 1):  # 只显示前50个
            print(f"{i}. [{ctrl_info['type']}] {ctrl_info['class']}")
            if ctrl_info['name']:
                print(f"   Name: {ctrl_info['name'][:60]}")
            if ctrl_info['id']:
                print(f"   ID: {ctrl_info['id']}")
            print(f"   深度: {ctrl_info['depth']}\n")
    else:
        print("❌ 未找到任何有趣的控件")
        print("这说明微信窗口的UIAutomation访问受限")
    
    print("\n按回车退出...")
    input()

if __name__ == "__main__":
    main()
