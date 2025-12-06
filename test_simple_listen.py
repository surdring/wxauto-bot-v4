"""
简化的监听测试 - 排查wechat_auto_bot_env_v4.py无法接收消息的问题
"""

import os
import sys
import time

# 添加wxauto路径
project_root = os.path.dirname(os.path.abspath(__file__))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)

from wxauto import WeChat

print("=" * 60)
print("简化监听测试")
print("=" * 60)

def test_callback(msg, chat):
    """测试回调"""
    print("=" * 60)
    print(f"✅ 收到消息！")
    print(f"  来自: {chat.who}")
    print(f"  类型: {msg.type}")
    if msg.type == 'text':
        print(f"  内容: {getattr(msg, 'content', '')}")
    print("=" * 60)

try:
    print("\n1. 初始化微信...")
    wx = WeChat()
    print(f"✅ 初始化成功: {wx.nickname}")
    
    print("\n2. 添加监听...")
    listen_list = ['longden', 'tongren']
    
    for contact in listen_list:
        print(f"   添加监听: {contact}")
        result = wx.AddListenChat(contact, test_callback)
        if result:
            print(f"   ✅ 成功: {contact}")
        else:
            print(f"   ❌ 失败: {contact}")
    
    print("\n3. 监听已启动，等待消息...")
    print("   向 longden 或 tongren 发送消息测试")
    print("   按 Ctrl+C 停止\n")
    
    while True:
        time.sleep(1)
        
except KeyboardInterrupt:
    print("\n停止监听")
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
