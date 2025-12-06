#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查找所有微信窗口（包括隐藏的、子窗口）
"""
import uiautomation as auto
import win32gui
import win32process
import psutil

def find_all_wechat_windows():
    """使用UIAutomation查找所有微信窗口"""
    print("="*70)
    print("方法1: UIAutomation 查找所有微信窗口")
    print("="*70 + "\n")
    
    wechat_windows = []
    for window in auto.GetRootControl().GetChildren():
        try:
            name = window.Name
            class_name = window.ClassName
            
            if name and ("微信" in name or "WeChat" in name or "Weixin" in name):
                rect = window.BoundingRectangle
                is_visible = window.IsVisible if hasattr(window, 'IsVisible') else None
                
                wechat_windows.append({
                    'name': name,
                    'class': class_name,
                    'size': f"{rect.right-rect.left}x{rect.bottom-rect.top}",
                    'pos': f"({rect.left},{rect.top})",
                    'visible': is_visible,
                    'handle': window.NativeWindowHandle,
                    'window': window
                })
        except:
            pass
    
    if wechat_windows:
        print(f"找到 {len(wechat_windows)} 个窗口:\n")
        for i, win in enumerate(wechat_windows, 1):
            print(f"{i}. 【{win['name']}】")
            print(f"   类名: {win['class']}")
            print(f"   大小: {win['size']}")
            print(f"   位置: {win['pos']}")
            print(f"   可见: {win['visible']}")
            print(f"   句柄: {win['handle']}")
            
            if 'mmui' in win['class']:
                print(f"   🌟 这是mmui窗口！")
            print()
    else:
        print("❌ 未找到窗口\n")
    
    return wechat_windows

def find_wechat_processes():
    """查找所有微信进程"""
    print("="*70)
    print("方法2: 查找所有微信进程")
    print("="*70 + "\n")
    
    wechat_processes = []
    for proc in psutil.process_iter(['pid', 'name', 'exe', 'cmdline']):
        try:
            if proc.info['name'] and 'weixin' in proc.info['name'].lower():
                wechat_processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'exe': proc.info['exe'],
                    'cmdline': proc.info['cmdline']
                })
        except:
            pass
    
    if wechat_processes:
        print(f"找到 {len(wechat_processes)} 个微信进程:\n")
        for i, proc in enumerate(wechat_processes, 1):
            print(f"{i}. PID: {proc['pid']}")
            print(f"   名称: {proc['name']}")
            print(f"   路径: {proc['exe']}")
            if proc['cmdline']:
                print(f"   命令行: {' '.join(proc['cmdline'])}")
            print()
    else:
        print("❌ 未找到进程\n")
    
    return wechat_processes

def find_windows_by_win32():
    """使用Win32 API查找所有微信窗口"""
    print("="*70)
    print("方法3: Win32 API 查找所有窗口（包括隐藏的）")
    print("="*70 + "\n")
    
    wechat_windows = []
    
    def enum_callback(hwnd, results):
        try:
            if win32gui.IsWindow(hwnd):
                title = win32gui.GetWindowText(hwnd)
                class_name = win32gui.GetClassName(hwnd)
                
                if title and ("微信" in title or "WeChat" in title or "Weixin" in title):
                    rect = win32gui.GetWindowRect(hwnd)
                    is_visible = win32gui.IsWindowVisible(hwnd)
                    
                    # 获取进程ID
                    _, pid = win32process.GetWindowThreadProcessId(hwnd)
                    
                    results.append({
                        'title': title,
                        'class': class_name,
                        'size': f"{rect[2]-rect[0]}x{rect[3]-rect[1]}",
                        'pos': f"({rect[0]},{rect[1]})",
                        'visible': is_visible,
                        'handle': hwnd,
                        'pid': pid
                    })
        except:
            pass
    
    win32gui.EnumWindows(enum_callback, wechat_windows)
    
    if wechat_windows:
        print(f"找到 {len(wechat_windows)} 个窗口:\n")
        for i, win in enumerate(wechat_windows, 1):
            print(f"{i}. 【{win['title']}】")
            print(f"   类名: {win['class']}")
            print(f"   大小: {win['size']}")
            print(f"   位置: {win['pos']}")
            print(f"   可见: {'是' if win['visible'] else '否'}")
            print(f"   句柄: {win['handle']}")
            print(f"   PID: {win['pid']}")
            print()
    else:
        print("❌ 未找到窗口\n")
    
    return wechat_windows

def check_window_children(window):
    """检查窗口的子窗口"""
    print("="*70)
    print("方法4: 检查窗口的所有子窗口")
    print("="*70 + "\n")
    
    def enum_child_windows(hwnd, depth=0):
        try:
            class_name = win32gui.GetClassName(hwnd)
            title = win32gui.GetWindowText(hwnd)
            rect = win32gui.GetWindowRect(hwnd)
            is_visible = win32gui.IsWindowVisible(hwnd)
            
            indent = "  " * depth
            print(f"{indent}├─ {class_name}")
            if title:
                print(f"{indent}│  标题: {title}")
            print(f"{indent}│  大小: {rect[2]-rect[0]}x{rect[3]-rect[1]}")
            print(f"{indent}│  可见: {'是' if is_visible else '否'}")
            
            if 'mmui' in class_name.lower():
                print(f"{indent}│  🌟 找到mmui窗口！")
            print()
            
            # 递归查找子窗口
            if depth < 3:  # 限制深度
                def child_callback(child_hwnd, _):
                    enum_child_windows(child_hwnd, depth + 1)
                
                win32gui.EnumChildWindows(hwnd, child_callback, None)
        except:
            pass
    
    if window:
        hwnd = window.NativeWindowHandle
        print(f"检查窗口: {window.Name}\n")
        enum_child_windows(hwnd)

def main():
    print("\n🔍 全面扫描所有微信窗口\n")
    
    # 方法1: UIAutomation
    ui_windows = find_all_wechat_windows()
    
    # 方法2: 进程扫描
    processes = find_wechat_processes()
    
    # 方法3: Win32 API
    win32_windows = find_windows_by_win32()
    
    # 方法4: 如果找到窗口，检查子窗口
    if ui_windows:
        print("\n" + "="*70)
        print("是否检查第一个窗口的子窗口？（可能找到隐藏的mmui窗口）")
        print("="*70)
        choice = input("\n按回车检查，或输入n跳过: ").strip().lower()
        if choice != 'n':
            check_window_children(ui_windows[0]['window'])
    
    # 总结
    print("\n" + "="*70)
    print("扫描总结")
    print("="*70 + "\n")
    
    print(f"UIAutomation找到: {len(ui_windows)} 个窗口")
    print(f"进程扫描找到: {len(processes)} 个进程")
    print(f"Win32 API找到: {len(win32_windows)} 个窗口")
    
    # 查找mmui窗口
    mmui_found = False
    for win in ui_windows:
        if 'mmui' in win['class']:
            print(f"\n✅ 找到mmui窗口: {win['name']} ({win['size']})")
            mmui_found = True
    
    if not mmui_found:
        print("\n❌ 未找到任何mmui窗口")
        print("\n💡 建议:")
        print("1. 确保微信已完全启动并登录")
        print("2. 尝试切换到聊天界面")
        print("3. 尝试最大化微信窗口")
        print("4. 检查微信版本是否支持UIAutomation")

if __name__ == "__main__":
    main()
