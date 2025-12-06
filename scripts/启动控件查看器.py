#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
启动UIAutomation控件查看器
"""
import sys
import os

# 添加uiautomation路径
try:
    import uiautomation as auto
    
    # 尝试运行automation的主窗口
    print("正在启动UIAutomation控件查看器...")
    print("说明：")
    print("1. 将鼠标移动到微信窗口")
    print("2. 查看左侧控件树")
    print("3. 查看右侧控件属性")
    print("4. 按Ctrl+1可以捕获当前鼠标下的控件")
    print("\n" + "="*60 + "\n")
    
    # 运行automation工具
    auto.main()
    
except ImportError:
    print("❌ 未找到uiautomation库")
    print("请安装: pip install uiautomation")
except AttributeError:
    # 如果没有main函数，使用备用方案
    print("使用备用方案...")
    from uiautomation.automation import ShowDesktop
    ShowDesktop()
except Exception as e:
    print(f"❌ 启动失败: {e}")
    print("\n备用方案：手动查看控件")
    print("="*60)
    
    import uiautomation as auto
    
    print("\n请将鼠标移动到微信窗口上，然后按回车...")
    input()
    
    # 获取鼠标下的控件
    control = auto.ControlFromCursor()
    
    print(f"\n当前控件信息:")
    print(f"Name: {control.Name}")
    print(f"ClassName: {control.ClassName}")
    print(f"ControlType: {control.ControlTypeName}")
    print(f"AutomationId: {control.AutomationId}")
    print(f"BoundingRectangle: {control.BoundingRectangle}")
    
    print("\n查找父窗口...")
    window = control
    depth = 0
    while window and depth < 20:
        print(f"  [{depth}] {window.ControlTypeName}: {window.ClassName} - {window.Name}")
        parent = window.GetParentControl()
        if not parent or parent == window:
            break
        window = parent
        depth += 1
    
    print("\n按回车退出...")
    input()
