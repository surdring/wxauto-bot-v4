"""
检查微信4.x消息控件的所有属性，找出区分friend/self的方法
"""

import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)

from wxauto import uia

print("=" * 60)
print("检查微信4.x消息控件属性")
print("=" * 60)
print("\n请执行以下步骤：")
print("1. 打开一个群的独立聊天窗口（双击群）")
print("2. 确保窗口中有：别人的消息 和 自己的消息")
print("3. 按回车继续...")
input()

# 查找独立窗口
print("\n正在查找独立聊天窗口...")
for window in uia.GetRootControl().GetChildren():
    if window.ClassName == 'mmui::ChatSingleWindow':
        print(f"\n找到独立窗口: {window.Name}")
        
        # 查找消息列表
        msg_list = window.ListControl(AutomationId='chat_message_list')
        if not msg_list.Exists(0):
            print("  未找到消息列表")
            continue
            
        print(f"  消息列表控件: {msg_list.ClassName}")
        
        # 获取所有消息
        messages = [ctrl for ctrl in msg_list.GetChildren() 
                   if ctrl.ClassName == 'mmui::ChatTextItemView']
        
        print(f"\n找到 {len(messages)} 条文本消息")
        print("\n" + "=" * 60)
        
        for i, msg in enumerate(messages[-5:], 1):  # 只显示最后5条
            print(f"\n消息 {i}:")
            print(f"  Name: {msg.Name[:30]}...")
            print(f"  ClassName: {msg.ClassName}")
            print(f"  ControlType: {msg.ControlTypeName}")
            
            rect = msg.BoundingRectangle
            print(f"  BoundingRectangle:")
            print(f"    left={rect.left}, right={rect.right}")
            print(f"    top={rect.top}, bottom={rect.bottom}")
            print(f"    width={rect.width()}, height={rect.height()}")
            
            # 检查子控件
            children = msg.GetChildren()
            print(f"  子控件数量: {len(children)}")
            if len(children) > 0:
                print(f"  子控件类型: {[c.ControlTypeName for c in children]}")
            
            # 检查其他可能的属性
            try:
                print(f"  AutomationId: {msg.AutomationId or '(空)'}")
                print(f"  ProcessId: {msg.ProcessId}")
                print(f"  NativeWindowHandle: {msg.NativeWindowHandle}")
            except:
                pass
        
        print("\n" + "=" * 60)
        print("\n📊 分析结果：")
        print("请对比最后几条消息，看看：")
        print("1. left/right 是否有差异？")
        print("2. 子控件数量是否有差异？")
        print("3. 其他属性是否有差异？")
        
        break
else:
    print("❌ 未找到独立聊天窗口")
    print("   请确保已双击打开群聊独立窗口")

input("\n按回车退出...")
