#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查微信的隐藏窗口，看是否有mmui窗口
"""
import uiautomation as auto
import win32gui
import win32con

def show_and_check_window(hwnd, title):
    """显示隐藏窗口并检查"""
    print(f"\n检查窗口: {title} (句柄: {hwnd})")
    print("="*60)
    
    # 尝试显示窗口
    try:
        win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
        print("✅ 已尝试显示窗口")
    except Exception as e:
        print(f"⚠️ 显示窗口失败: {e}")
    
    # 使用UIAutomation访问
    try:
        control = auto.ControlFromHandle(hwnd)
        if control:
            print(f"类名: {control.ClassName}")
            print(f"名称: {control.Name}")
            
            # 检查是否是mmui
            if 'mmui' in control.ClassName:
                print("🌟🌟🌟 找到mmui窗口！")
                return True
            
            # 深度遍历查找mmui子控件
            print("\n深度查找mmui子控件...")
            mmui_found = find_mmui_children(control)
            
            if mmui_found:
                print("🌟 在子控件中找到mmui！")
                return True
        else:
            print("❌ 无法通过UIAutomation访问")
    except Exception as e:
        print(f"❌ 访问失败: {e}")
    
    return False

def find_mmui_children(control, depth=0, max_depth=5):
    """递归查找mmui控件"""
    if depth > max_depth:
        return False
    
    try:
        class_name = control.ClassName
        if class_name and 'mmui' in class_name.lower():
            indent = "  " * depth
            print(f"{indent}✅ 找到: {class_name}")
            return True
        
        for child in control.GetChildren():
            if find_mmui_children(child, depth + 1, max_depth):
                return True
    except:
        pass
    
    return False

def main():
    print("="*60)
    print("检查微信隐藏窗口")
    print("="*60)
    
    # 查找所有微信窗口
    target_windows = []
    
    def enum_callback(hwnd, results):
        try:
            title = win32gui.GetWindowText(hwnd)
            class_name = win32gui.GetClassName(hwnd)
            
            if title and ("微信" in title or "WeChat" in title or "Weixin" in title):
                is_visible = win32gui.IsWindowVisible(hwnd)
                rect = win32gui.GetWindowRect(hwnd)
                
                results.append({
                    'hwnd': hwnd,
                    'title': title,
                    'class': class_name,
                    'visible': is_visible,
                    'size': f"{rect[2]-rect[0]}x{rect[3]-rect[1]}"
                })
        except:
            pass
    
    win32gui.EnumWindows(enum_callback, target_windows)
    
    print(f"\n找到 {len(target_windows)} 个微信窗口\n")
    
    # 列出所有窗口
    for i, win in enumerate(target_windows, 1):
        status = "✅ 可见" if win['visible'] else "⚠️ 隐藏"
        print(f"{i}. {status} - {win['title']}")
        print(f"   类名: {win['class']}")
        print(f"   大小: {win['size']}")
        print(f"   句柄: {win['hwnd']}")
        
        if 'mmui' in win['class']:
            print(f"   🌟 这是mmui窗口！")
        print()
    
    # 检查每个窗口
    print("\n" + "="*60)
    print("开始逐个检查窗口...")
    print("="*60)
    
    mmui_found = False
    for i, win in enumerate(target_windows, 1):
        print(f"\n[{i}/{len(target_windows)}] 检查: {win['title']}")
        
        if show_and_check_window(win['hwnd'], win['title']):
            mmui_found = True
            print(f"\n🎉 成功！mmui窗口在: {win['title']}")
            break
        
        input("\n按回车检查下一个窗口...")
    
    print("\n" + "="*60)
    if mmui_found:
        print("✅ 找到mmui窗口！")
        print("\n现在可以:")
        print("1. 使用这个窗口进行UIAutomation操作")
        print("2. 重新运行wxauto代码")
    else:
        print("❌ 未找到mmui窗口")
        print("\n结论: 你的微信4.1.2.17版本不支持UIAutomation")
        print("\n建议:")
        print("1. 使用键盘+剪贴板方案")
        print("2. 或者寻找支持mmui的微信版本")
    print("="*60)

if __name__ == "__main__":
    main()
