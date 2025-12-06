#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试自动启用讲述人功能
"""
import sys
import os

# 添加wxauto路径（从scripts目录运行）
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'wxauto'))

from wxauto import WeChat
import time

def test_auto_narrator():
    """测试自动启用讲述人"""
    print("="*70)
    print("测试自动启用讲述人功能")
    print("="*70 + "\n")
    
    print("正在初始化微信（会自动启用讲述人）...")
    print("提示: 讲述人会朗读屏幕内容\n")
    
    try:
        # 初始化微信（自动启用讲述人）
        wx = WeChat()
        
        print("\n✅ 微信初始化成功！")
        print(f"   窗口类名: {wx.window.ClassName}")
        print(f"   微信版本: {wx.wechat_version}")
        
        # 测试获取会话列表
        print("\n正在获取会话列表...")
        sessions = wx.GetSessionList()
        
        if sessions:
            print(f"✅ 获取到 {len(sessions)} 个会话:\n")
            for i, session in enumerate(sessions[:5], 1):
                print(f"  {i}. {session['name']}")
                if session.get('new_message'):
                    print(f"     🔴 有新消息")
        else:
            print("⚠️ 未获取到会话（可能微信还未完全登录）")
        
        # 测试发送消息
        print("\n是否测试发送消息? (输入联系人名称，或直接回车跳过)")
        contact = input("联系人: ").strip()
        
        if contact:
            print(f"\n正在发送测试消息到 {contact}...")
            msg = "🤖 这是wxauto自动讲述人功能测试"
            result = wx.SendMsg(msg, contact)
            
            if result.success:
                print("✅ 消息发送成功!")
            else:
                print(f"❌ 发送失败: {result.message}")
        
        print("\n测试完成！按回车关闭...")
        input()
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_auto_narrator()
