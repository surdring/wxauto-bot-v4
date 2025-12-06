"""
验证业务代码兼容性
测试当前实现是否能支持 wechat_auto_bot_env_v4.py
"""
import sys
sys.path.insert(0, '..')

from wxauto import WeChat

def test_basic_compatibility():
    """测试基础兼容性"""
    print("="*70)
    print("验证业务代码兼容性")
    print("="*70 + "\n")
    
    print("测试1: 初始化微信")
    try:
        wx = WeChat()
        print(f"✅ 初始化成功: {wx.nickname}")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return False
    
    print("\n测试2: GetSession()")
    try:
        sessions = wx.GetSession()
        print(f"✅ GetSession() 成功: {len(sessions)} 个会话")
    except Exception as e:
        print(f"❌ GetSession() 失败: {e}")
        return False
    
    print("\n测试3: 添加监听")
    try:
        test_contact = "文件传输助手"  # 修改为实际联系人
        
        def callback(msg, chat):
            print(f"收到消息: {msg.type} - {msg.content[:30]}")
        
        chat = wx.AddListenChat(test_contact, callback)
        if chat:
            print(f"✅ AddListenChat() 成功: {test_contact}")
        else:
            print(f"⚠️  AddListenChat() 返回None（可能联系人不存在）")
    except Exception as e:
        print(f"❌ AddListenChat() 失败: {e}")
        return False
    
    print("\n测试4: GetNewMessage()")
    try:
        if chat:
            messages = chat.GetNewMessage()
            print(f"✅ GetNewMessage() 成功: {len(messages)} 条新消息")
            
            if messages:
                msg = messages[0]
                print(f"   消息类型: {msg.type}")
                print(f"   发送者: {msg.sender}")
                print(f"   属性: {msg.attr}")
                print(f"   内容: {msg.content[:50]}")
        else:
            print("⚠️  跳过（chat为None）")
    except Exception as e:
        print(f"❌ GetNewMessage() 失败: {e}")
        return False
    
    print("\n测试5: 消息转发接口")
    try:
        if chat and messages:
            msg = messages[0]
            # 测试forward方法是否存在
            if hasattr(msg, 'forward'):
                print("✅ Message.forward() 方法存在")
            else:
                print("❌ Message.forward() 方法不存在")
        else:
            print("⚠️  跳过（无消息）")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    print("\n测试6: 发送消息")
    try:
        test_msg = "[测试消息] 兼容性测试"
        result = wx.SendMsg(test_msg, test_contact)
        if result:
            print(f"✅ SendMsg() 成功")
        else:
            print(f"⚠️  SendMsg() 返回False")
    except Exception as e:
        print(f"❌ SendMsg() 失败: {e}")
        return False
    
    print("\n" + "="*70)
    print("✅ 基础兼容性测试通过！")
    print("="*70)
    print("\n业务代码应该可以正常运行。")
    print("建议：")
    print("1. 运行 wechat_auto_bot_env_v4.py")
    print("2. 测试消息监听和转发")
    print("3. 如有问题，查看日志排查")
    
    return True

if __name__ == "__main__":
    print("\n⚠️  请确保:")
    print("1. 微信已登录")
    print("2. 修改脚本中的 test_contact 为实际联系人")
    print("\n按回车开始测试...")
    input()
    
    try:
        test_basic_compatibility()
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n测试完成！")
