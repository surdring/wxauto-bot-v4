#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
诊断窗口查找问题
对比uiautomation直接查找 vs wxauto的FindWindow
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'wxauto'))

# 先导入wxauto的uia模块
from wxauto import uia

print("\n" + "="*80)
print("方法1: 使用 uiautomation 直接查找")
print("="*80)

# 方法1: 直接遍历所有窗口（探索工具集的方式）
print("\n遍历所有顶层窗口...")
wechat_windows = []
for window in uia.GetRootControl().GetChildren():
    try:
        name = window.Name
        class_name = window.ClassName
        
        # 检查是否是微信窗口
        if 'mmui::MainWindow' in class_name or 'mmui::ChatSingleWindow' in class_name:
            wechat_windows.append({
                'name': name,
                'class_name': class_name,
                'handle': window.NativeWindowHandle
            })
    except:
        pass

print(f"✅ 找到 {len(wechat_windows)} 个微信窗口:")
for i, win in enumerate(wechat_windows, 1):
    print(f"  {i}. {win['class_name']} - {win['name']} (句柄: {win['handle']})")

# 方法2: 使用WindowControl直接查找
print("\n" + "="*80)
print("方法2: 使用 uia.WindowControl 查找")
print("="*80)

main_window = uia.WindowControl(ClassName='mmui::MainWindow', searchDepth=1)
if main_window.Exists(maxSearchSeconds=1):
    print(f"✅ 找到主窗口: {main_window.Name}")
    print(f"   句柄: {main_window.NativeWindowHandle}")
else:
    print("❌ 未找到主窗口")

# 方法3: 使用wxauto的工具函数
print("\n" + "="*80)
print("方法3: 使用 wxauto 的 FindWindow")
print("="*80)

from wxauto.utils import FindWindow, GetAllWindows

try:
    # 使用FindWindow（wxauto的方式）
    hwnd = FindWindow(classname='mmui::MainWindow')
    if hwnd:
        print(f"✅ FindWindow找到句柄: {hwnd}")
    else:
        print("❌ FindWindow未找到窗口")
except Exception as e:
    print(f"❌ FindWindow出错: {e}")

# 使用GetAllWindows
print("\n使用 GetAllWindows...")
try:
    all_wins = GetAllWindows()
    print(f"   总共获取到 {len(all_wins)} 个窗口")
    
    # 打印前10个窗口看看
    print(f"   前10个窗口:")
    for hwnd, cls, name in all_wins[:10]:
        print(f"     - 类名:{cls[:30]:<30} 标题:{name[:30]}")
    
    wechat_wins = [w for w in all_wins if 'mmui::MainWindow' in w[1] or 'mmui::ChatSingleWindow' in w[1]]
    print(f"\n✅ GetAllWindows找到 {len(wechat_wins)} 个微信窗口:")
    for hwnd, cls, name in wechat_wins[:5]:
        print(f"  - {cls} - {name} (句柄: {hwnd})")
except Exception as e:
    print(f"❌ GetAllWindows出错: {e}")
    import traceback
    traceback.print_exc()

# 方法4: 尝试初始化WeChat
print("\n" + "="*80)
print("方法4: 尝试初始化 WeChat()")
print("="*80)

try:
    from wxauto import WeChat
    wx = WeChat(debug=True)
    print(f"✅ WeChat初始化成功!")
    print(f"   昵称: {wx.nickname}")
    print(f"   主窗口控件类名: {wx._api.control.ClassName}")
    print(f"   NavigationBox: {'已加载' if hasattr(wx._api, 'NavigationBox') else '未加载'}")
    print(f"   SessionBox: {'已加载' if hasattr(wx._api, 'SessionBox') else '未加载'}")
    print(f"   ChatBox: {'已加载' if hasattr(wx._api, 'ChatBox') else '未加载'}")
except Exception as e:
    print(f"❌ WeChat初始化失败: {e}")
    import traceback
    traceback.print_exc()

# 方法5: 调试控件树结构
print("\n" + "="*80)
print("方法5: 调试主窗口控件树结构")
print("="*80)

try:
    # 找到主窗口
    main_window = uia.WindowControl(ClassName='mmui::MainWindow', searchDepth=1)
    if main_window.Exists(maxSearchSeconds=1):
        print(f"✅ 找到主窗口: {main_window.Name}\n")
        
        # 显示第1层子控件
        print("第1层子控件:")
        children_1 = main_window.GetChildren()
        for i, child in enumerate(children_1):
            print(f"  [{i}] {child.ControlTypeName} - ClassName: '{child.ClassName}' - Name: '{child.Name[:50] if child.Name else ''}'")
        
        # 尝试找到QWidget控件（MainControl1）
        print("\n查找QWidget控件 (MainControl1):")
        main_control_1 = [c for c in children_1 if c.ClassName == 'QWidget']
        if main_control_1:
            mc1 = main_control_1[0]
            print(f"✅ 找到 MainControl1: {mc1.ControlTypeName}")
            
            # 显示MainControl1的第一个子控件
            print("\nMainControl1 的第一个子控件 (MainControl2):")
            mc2 = mc1.GetFirstChildControl()
            if mc2:
                print(f"✅ MainControl2: {mc2.ControlTypeName} - ClassName: '{mc2.ClassName}'")
                
                # 显示MainControl2的所有子控件
                print("\nMainControl2 的子控件:")
                mc2_children = mc2.GetChildren()
                for i, child in enumerate(mc2_children):
                    print(f"  [{i}] {child.ControlTypeName} - ClassName: '{child.ClassName}' - Name: '{child.Name[:30] if child.Name else ''}'")
                
                if len(mc2_children) >= 3:
                    print("\n✅ 控件结构正常 - 有3个子控件（导航、会话列表、聊天框）")
                else:
                    print(f"\n❌ 控件结构异常 - 只有{len(mc2_children)}个子控件，期望3个")
                    
                    # 如果只有1个子控件，继续往下展开
                    if len(mc2_children) == 1:
                        xview = mc2_children[0]
                        print(f"\n继续展开 {xview.ClassName} 的子控件:")
                        xview_children = xview.GetChildren()
                        for i, child in enumerate(xview_children):
                            print(f"  [{i}] {child.ControlTypeName} - ClassName: '{child.ClassName}' - Name: '{child.Name[:30] if child.Name else ''}'")
                        
                        if len(xview_children) >= 3:
                            print(f"\n✅ 找到了！{xview.ClassName} 的子控件有{len(xview_children)}个，这才是真正的3个组件！")
                        elif len(xview_children) == 1:
                            # 还需要继续展开
                            print(f"\n继续展开...")
                            next_level = xview_children[0]
                            next_children = next_level.GetChildren()
                            for i, child in enumerate(next_children):
                                print(f"  [{i}] {child.ControlTypeName} - ClassName: '{child.ClassName}' - Name: '{child.Name[:30] if child.Name else ''}'")
                            if len(next_children) >= 3:
                                print(f"\n✅ 找到了！需要再深入一层才能找到3个组件")
            else:
                print("❌ MainControl2 为 None!")
        else:
            print("❌ 未找到QWidget的 MainControl1!")
            print("\n尝试显示所有第1层控件的详细信息:")
            for i, child in enumerate(children_1):
                print(f"\n  控件[{i}]:")
                print(f"    ControlType: {child.ControlTypeName}")
                print(f"    ClassName: '{child.ClassName}'")
                print(f"    Name: '{child.Name}'")
                print(f"    AutomationId: '{child.AutomationId}'")
    else:
        print("❌ 未找到主窗口")
except Exception as e:
    print(f"❌ 调试失败: {e}")
    import traceback
    traceback.print_exc()

# 方法6: 专门查找搜索框
print("\n" + "="*80)
print("方法6: 专门查找搜索框位置")
print("="*80)

try:
    main_window = uia.WindowControl(ClassName='mmui::MainWindow', searchDepth=1)
    if main_window.Exists(maxSearchSeconds=1):
        print("✅ 找到主窗口\n")
        
        # 方式1：查找所有EditControl
        print("方式1: 查找所有EditControl...")
        def find_all_edit_controls(ctrl, depth=0, max_depth=10, found_list=None):
            if found_list is None:
                found_list = []
            if depth > max_depth:
                return found_list
            
            try:
                children = ctrl.GetChildren()
                for child in children:
                    if child.ControlTypeName == 'EditControl':
                        found_list.append({
                            'depth': depth,
                            'name': child.Name,
                            'class': child.ClassName,
                            'auto_id': child.AutomationId
                        })
                    find_all_edit_controls(child, depth+1, max_depth, found_list)
            except:
                pass
            return found_list
        
        edits = find_all_edit_controls(main_window)
        print(f"找到 {len(edits)} 个EditControl:")
        for i, edit in enumerate(edits[:10], 1):  # 只显示前10个
            print(f"  [{i}] 深度:{edit['depth']} 类名:{edit['class'][:30]:<30} 名称:{edit['name'][:30]}")
        
        # 方式2：专门查找"搜索"相关的控件
        print("\n方式2: 查找包含'搜索'的控件...")
        search_controls = [e for e in edits if e['name'] and '搜索' in e['name']]
        if search_controls:
            print(f"找到 {len(search_controls)} 个包含'搜索'的EditControl:")
            for sc in search_controls:
                print(f"  - 深度:{sc['depth']} 类名:{sc['class']} 名称:{sc['name']}")
        else:
            print("❌ 未找到包含'搜索'的EditControl")
        
        # 方式3：查找mmui::XValidatorTextEdit
        print("\n方式3: 查找mmui::XValidatorTextEdit...")
        validator_edits = [e for e in edits if 'XValidator' in e['class']]
        if validator_edits:
            print(f"找到 {len(validator_edits)} 个XValidatorTextEdit:")
            for ve in validator_edits:
                print(f"  - 深度:{ve['depth']} 类名:{ve['class']} 名称:{ve['name']}")
        else:
            print("❌ 未找到XValidatorTextEdit")
except Exception as e:
    print(f"❌ 调试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("诊断完成")
print("="*80)
