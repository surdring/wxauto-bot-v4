#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
使用原生UIAutomation COM接口访问微信
模拟Inspect.exe的方式
"""
import comtypes.client

def main():
    print("="*70)
    print("使用原生UIAutomation COM接口")
    print("="*70 + "\n")
    
    try:
        # 创建UIAutomation对象
        print("正在初始化UIAutomation...")
        uia = comtypes.client.CreateObject("UIAutomationCore.CUIAutomation", interface=comtypes.gen.UIAutomationClient.IUIAutomation)
        print("✅ 初始化成功\n")
        
        # 获取根元素
        root = uia.GetRootElement()
        print("✅ 获取根元素\n")
        
        # 查找微信窗口
        print("正在查找微信窗口...")
        condition = uia.CreatePropertyCondition(
            comtypes.gen.UIAutomationClient.UIA_NamePropertyId,
            "微信"
        )
        
        wechat_window = root.FindFirst(
            comtypes.gen.UIAutomationClient.TreeScope_Children,
            condition
        )
        
        if wechat_window:
            print("✅ 找到微信窗口\n")
            
            # 获取窗口信息
            name = wechat_window.CurrentName
            class_name = wechat_window.CurrentClassName
            automation_id = wechat_window.CurrentAutomationId
            
            print("窗口信息:")
            print(f"  Name: {name}")
            print(f"  ClassName: {class_name}")
            print(f"  AutomationId: {automation_id}")
            
            if 'mmui' in class_name:
                print("\n🎉🎉🎉 找到mmui窗口！")
            else:
                print(f"\n⚠️ 窗口类名是: {class_name}")
                print("   不是mmui窗口")
            
            # 深度遍历查找mmui控件
            print("\n正在深度遍历查找mmui控件...")
            find_mmui_controls(wechat_window, uia)
            
        else:
            print("❌ 未找到微信窗口")
    
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

def find_mmui_controls(element, uia, depth=0, max_depth=10):
    """递归查找mmui控件"""
    if depth > max_depth:
        return False
    
    try:
        class_name = element.CurrentClassName
        name = element.CurrentName
        automation_id = element.CurrentAutomationId
        
        # 检查是否是mmui
        if class_name and 'mmui' in class_name.lower():
            indent = "  " * depth
            print(f"{indent}✅ 找到mmui控件:")
            print(f"{indent}   ClassName: {class_name}")
            if name:
                print(f"{indent}   Name: {name}")
            if automation_id:
                print(f"{indent}   AutomationId: {automation_id}")
            print()
            return True
        
        # 获取所有子元素
        tree_walker = uia.RawViewWalker
        child = tree_walker.GetFirstChildElement(element)
        
        found_any = False
        while child:
            if find_mmui_controls(child, uia, depth + 1, max_depth):
                found_any = True
            child = tree_walker.GetNextSiblingElement(child)
        
        return found_any
    
    except:
        return False

if __name__ == "__main__":
    main()
