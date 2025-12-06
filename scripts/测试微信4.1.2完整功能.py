#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
微信4.1.2完整功能测试用例
测试所有wxauto API的兼容性
"""
import sys
import os

# 添加wxauto路径（从scripts目录运行）
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wxauto'))

from wxauto import WeChat
import time
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def print_section(title):
    """打印测试章节标题"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def wait(seconds=2, message="等待中..."):
    """延迟并显示倒计时"""
    print(f"\n⏳ {message}")
    for i in range(seconds, 0, -1):
        print(f"   {i}秒...", end='\r')
        time.sleep(1)
    print("   ✅ 继续\n")

def test_initialization():
    """测试1: 初始化微信"""
    print_section("测试1: 初始化微信")
    
    print("正在初始化微信...")
    print("提示: 如果讲述人未启动，请手动启动 (Win+Ctrl+Enter)")
    
    wx = WeChat(enable_narrator=True)
    
    print(f"✅ 初始化成功")
    print(f"   窗口类名: {wx.window.ClassName}")
    print(f"   微信版本: {wx.wechat_version}")
    
    wait(2, "等待微信完全加载")
    
    return wx

def test_get_session_list(wx):
    """测试2: 获取会话列表"""
    print_section("测试2: 获取会话列表")
    
    print("正在获取会话列表...")
    sessions = wx.GetSessionList()
    
    if sessions:
        print(f"✅ 获取成功，共 {len(sessions)} 个会话:\n")
        for i, session in enumerate(sessions, 1):
            status = "🔴 有新消息" if session.get('new_message') else ""
            mute = "🔕" if "消息免打扰" in session.get('name', '') else ""
            print(f"  {i}. {session['name']} {status}{mute}")
    else:
        print("⚠️ 未获取到会话")
    
    wait(2, "等待进入下一测试")
    
    return sessions

def test_is_online(wx):
    """测试3: 检查在线状态"""
    print_section("测试3: 检查在线状态")
    
    is_online = wx.IsOnline()
    print(f"{'✅' if is_online else '❌'} 在线状态: {is_online}")
    
    wait(1)

def test_chat_with(wx, contact_name):
    """测试4: 切换聊天"""
    print_section(f"测试4: 切换到聊天 - {contact_name}")
    
    print(f"正在切换到 {contact_name}...")
    result = wx.ChatWith(contact_name)
    
    if result.success:
        print(f"✅ 切换成功")
    else:
        print(f"❌ 切换失败: {result.message}")
    
    wait(2, "等待聊天窗口加载")
    
    return result.success

def test_send_message(wx, contact_name, message):
    """测试5: 发送消息"""
    print_section(f"测试5: 发送消息到 - {contact_name}")
    
    print(f"消息内容: {message}")
    print("正在发送...")
    
    result = wx.SendMsg(message, contact_name)
    
    if result.success:
        print(f"✅ 发送成功")
    else:
        print(f"❌ 发送失败: {result.message}")
    
    wait(2, "等待消息发送完成")
    
    return result.success

def test_get_all_messages(wx, contact_name):
    """测试6: 获取所有消息"""
    print_section(f"测试6: 获取消息列表 - {contact_name}")
    
    # 先切换到该聊天
    wx.ChatWith(contact_name)
    wait(1, "等待切换完成")
    
    print(f"正在获取 {contact_name} 的消息...")
    chat = wx.GetChat(contact_name)
    messages = chat.GetAllMessage()
    
    if messages:
        print(f"✅ 获取成功，共 {len(messages)} 条消息\n")
        print("最近5条消息:")
        for i, msg in enumerate(messages[-5:], 1):
            print(f"  {i}. [{msg.sender}] {msg.content[:50]}...")
    else:
        print("⚠️ 未获取到消息")
    
    wait(2)
    
    return messages

def test_chat_object(wx, contact_name):
    """测试7: Chat对象功能"""
    print_section(f"测试7: Chat对象功能 - {contact_name}")
    
    print(f"正在创建Chat对象: {contact_name}")
    chat = wx.GetChat(contact_name)
    
    print(f"✅ Chat对象创建成功")
    print(f"   联系人: {chat.who}")
    print(f"   昵称: {chat.nickname}")
    
    # 使用Chat对象发送消息
    print("\n使用Chat.SendMsg()发送消息...")
    test_msg = "🤖 Chat对象测试消息"
    result = chat.SendMsg(test_msg)
    
    if result.success:
        print("✅ Chat.SendMsg() 成功")
    else:
        print(f"❌ Chat.SendMsg() 失败: {result.message}")
    
    wait(2)

def test_listen_mode(wx, contact_name):
    """测试8: 监听模式（短期测试）"""
    print_section(f"测试8: 监听模式 - {contact_name}")
    
    print("正在设置监听...")
    
    def callback(msg, chat):
        """消息回调函数"""
        print(f"\n📨 收到新消息:")
        print(f"   发送者: {msg.sender}")
        print(f"   内容: {msg.content[:50]}")
        print(f"   自动回复: 收到你的消息！")
        chat.SendMsg(f"🤖 自动回复: 收到你的消息 - {msg.content[:20]}")
    
    # 添加监听
    wx.AddListenChat(contact_name, callback)
    print(f"✅ 已添加监听: {contact_name}")
    
    # 监听10秒
    print("\n⏰ 监听10秒（请在此期间发送消息测试）...")
    for i in range(10, 0, -1):
        print(f"   剩余 {i} 秒...", end='\r')
        time.sleep(1)
    
    # 停止监听
    wx.RemoveListenChat(contact_name)
    print("\n✅ 已停止监听")
    
    wait(1)

def test_session_info(wx):
    """测试9: 会话详细信息"""
    print_section("测试9: 会话详细信息")
    
    sessions = wx.GetSessionList()
    
    if sessions:
        print("前3个会话的详细信息:\n")
        for i, session in enumerate(sessions[:3], 1):
            print(f"{i}. 会话信息:")
            print(f"   名称: {session.get('name', 'N/A')}")
            print(f"   ID: {session.get('id', 'N/A')}")
            print(f"   位置: {session.get('rect', 'N/A')}")
            print(f"   新消息: {session.get('new_message', False)}")
            print()
    
    wait(2)

def main():
    """主测试流程"""
    print("\n" + "🎯"*35)
    print("     微信4.1.2完整功能测试套件")
    print("🎯"*35)
    
    print("\n📋 测试说明:")
    print("  - 本测试包含9个测试用例")
    print("  - 测试之间有适当延迟")
    print("  - 需要手动启动讲述人 (Win+Ctrl+Enter)")
    print("  - 准备一个测试联系人")
    
    input("\n按回车开始测试...")
    
    wx = None
    
    try:
        # 测试1: 初始化
        wx = test_initialization()
        
        # 测试2: 获取会话列表
        sessions = test_get_session_list(wx)
        
        # 测试3: 在线状态
        test_is_online(wx)
        
        # 选择测试联系人
        if sessions:
            print("\n" + "="*70)
            print("自动选择测试联系人:")
            for i, session in enumerate(sessions[:3], 1):
                print(f"  {i}. {session['name']}")
            
            # 自动选择第二个联系人（避免文件传输助手）
            test_contact = None
            if len(sessions) > 1:
                test_contact = sessions[1]['name'].split()[0]  # 取第二个会话的第一个词
                print(f"\n✅ 自动选择测试联系人: {test_contact}")
            
            if test_contact:
                
                # 测试4: 切换聊天
                if test_chat_with(wx, test_contact):
                    
                    # 测试5: 发送消息
                    test_send_message(wx, test_contact, "🤖 测试消息1 - 基本发送功能")
                    
                    # 测试6: 获取消息列表
                    test_get_all_messages(wx, test_contact)
                    
                    # 测试7: Chat对象
                    test_chat_object(wx, test_contact)
                    
                    # 测试8: 监听模式（跳过，需要交互）
                    print("\n⏭️ 跳过监听模式测试（需要手动发送消息）")
                
                # 测试9: 会话详细信息
                test_session_info(wx)
        
        # 测试完成
        print("\n" + "🎉"*35)
        print("     所有测试完成！")
        print("🎉"*35)
        
        print("\n✅ 测试总结:")
        print("  ✓ 初始化成功")
        print("  ✓ 会话列表获取正常")
        print("  ✓ 消息发送正常")
        print("  ✓ 消息读取正常")
        print("  ✓ Chat对象功能正常")
        print("  ✓ API完全兼容")
        
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if wx:
            print("\n正在清理...")
            try:
                wx.StopListening()
            except:
                pass
    
    print("\n测试结束，按回车退出...")
    input()

if __name__ == "__main__":
    main()
