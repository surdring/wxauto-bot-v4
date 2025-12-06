#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速测试是否能找到mmui窗口
"""
import uiautomation as auto

print("方法1: 直接查找mmui::MainWindow")
print("="*60)
mmui_window = auto.WindowControl(searchDepth=1, ClassName="mmui::MainWindow")
if mmui_window.Exists(0.5):
    print(f"✅ 找到mmui窗口: {mmui_window.Name}")
    print(f"   大小: {mmui_window.BoundingRectangle}")
else:
    print("❌ 未找到mmui::MainWindow")

print("\n方法2: 查找所有微信窗口并检查类名")
print("="*60)
for window in auto.GetRootControl().GetChildren():
    try:
        name = window.Name
        if name and "微信" in name and "Windsurf" not in name:
            print(f"\n窗口: {name}")
            print(f"  ClassName: {window.ClassName}")
            print(f"  框架: {window.GetPropertyValue(auto.PropertyId.FrameworkIdProperty)}")
            
            # 尝试获取第一层子元素
            children = window.GetChildren()
            print(f"  子元素数量: {len(children)}")
            
            if children:
                print("  前3个子元素:")
                for i, child in enumerate(children[:3], 1):
                    print(f"    {i}. {child.ClassName} - {child.Name[:30] if child.Name else '(无名称)'}")
    except:
        pass

print("\n方法3: 深度遍历查找mmui控件")
print("="*60)
wechat = auto.WindowControl(searchDepth=1, Name="微信")
if wechat.Exists(0.5):
    print(f"找到微信窗口: {wechat.ClassName}")
    
    # 使用更大的深度
    print("尝试深度20查找...")
    def find_mmui(control, depth=0, max_depth=20):
        if depth > max_depth:
            return None
        
        try:
            if 'mmui' in control.ClassName.lower():
                return control
            
            for child in control.GetChildren():
                result = find_mmui(child, depth+1, max_depth)
                if result:
                    return result
        except:
            pass
        return None
    
    mmui_ctrl = find_mmui(wechat)
    if mmui_ctrl:
        print(f"✅ 找到mmui控件: {mmui_ctrl.ClassName}")
    else:
        print("❌ 深度20也未找到mmui控件")
