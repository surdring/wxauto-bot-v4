"""
微信4.x测试工具集
整合所有测试功能到一个脚本
"""
import sys
sys.path.insert(0, '..')

import logging
from datetime import datetime
import os

# 配置日志
os.makedirs('../logs', exist_ok=True)
log_filename = f"../logs/test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logging.getLogger().handlers[1].setLevel(logging.INFO)

from wxauto import WeChat

def test_session_list():
    """测试：获取会话列表"""
    print("\n" + "="*70)
    print("测试：GetSessionList() - 获取会话列表")
    print("="*70 + "\n")
    
    wx = WeChat()
    sessions = wx.GetSessionList()
    
    if sessions:
        print(f"✅ 获取到 {len(sessions)} 个会话\n")
        for i, session in enumerate(sessions, 1):
            name = session['name']
            session_id = session['id']
            print(f"{i}. {name}")
            print(f"   ID: {session_id}\n")
    else:
        print("❌ 未获取到会话")

def test_get_messages():
    """测试：获取消息"""
    print("\n" + "="*70)
    print("测试：GetAllMessage() 和 GetNewMessage()")
    print("="*70 + "\n")
    
    contact = input("请输入要测试的联系人名称（如：文件传输助手）: ").strip()
    if not contact:
        print("❌ 未输入联系人名称")
        return
    
    wx = WeChat()
    chat = wx.AddListenChat(contact, lambda msg, chat: None)
    
    if not chat:
        print(f"❌ 无法创建 {contact} 的Chat对象")
        return
    
    # 测试GetAllMessage
    print(f"\n获取 {contact} 的所有消息...")
    messages = chat.GetAllMessage()
    
    if messages:
        print(f"✅ 获取到 {len(messages)} 条消息")
        print("\n最后3条消息:")
        for msg in messages[-3:]:
            print(f"  [{msg.sender}]: {msg.content[:50]}")
    else:
        print("⚠️  未获取到消息")

def test_listener():
    """测试：监听功能"""
    print("\n" + "="*70)
    print("测试：完整监听+自动回复")
    print("="*70 + "\n")
    
    contacts_input = input("请输入要监听的联系人（多个用逗号分隔）: ").strip()
    if not contacts_input:
        print("❌ 未输入联系人")
        return
    
    contacts = [c.strip() for c in contacts_input.split(',')]
    
    def on_message(msg, chat):
        print(f"\n📩 收到新消息!")
        print(f"  来自: {chat.who}")
        print(f"  发送者: {msg.sender}")
        print(f"  内容: {msg.content[:100]}")
        
        # 自动回复
        reply = f"[自动回复] 收到: {msg.content[:30]}"
        chat.SendMsg(reply)
        print(f"  ✅ 已回复")
    
    wx = WeChat()
    
    print(f"\n添加 {len(contacts)} 个监听对象...")
    for contact in contacts:
        wx.AddListenChat(contact, on_message)
        print(f"  ✅ {contact}")
    
    print(f"\n当前监听 {len(wx.listen)} 个对象")
    print("\n⚠️  监听中... (按 Ctrl+C 停止)")
    print("向被监听的联系人发送消息以测试\n")
    
    try:
        wx.KeepRunning()
    except KeyboardInterrupt:
        print("\n\n停止监听")

def test_send_message():
    """测试：发送消息"""
    print("\n" + "="*70)
    print("测试：SendMsg() - 发送消息")
    print("="*70 + "\n")
    
    contact = input("发送给: ").strip()
    message = input("消息内容: ").strip()
    
    if not contact or not message:
        print("❌ 输入不完整")
        return
    
    wx = WeChat()
    result = wx.SendMsg(message, contact)
    
    if result:
        print("✅ 发送成功")
    else:
        print("❌ 发送失败")

def show_menu():
    """显示菜单"""
    print("\n" + "="*70)
    print("微信4.x测试工具集")
    print("="*70)
    print("\n请选择测试项:")
    print("  1. 测试会话列表 (GetSessionList)")
    print("  2. 测试获取消息 (GetAllMessage/GetNewMessage)")
    print("  3. 测试发送消息 (SendMsg)")
    print("  4. 测试监听功能 (完整流程)")
    print("  5. 全部测试")
    print("  0. 退出")
    print()

def main():
    """主函数"""
    print(f"详细日志: {log_filename}")
    print("\n⚠️  请确保:")
    print("1. 微信已登录")
    print("2. 左侧有要测试的联系人")
    
    while True:
        show_menu()
        choice = input("请选择 [0-5]: ").strip()
        
        try:
            if choice == '0':
                print("\n退出测试")
                break
            elif choice == '1':
                test_session_list()
            elif choice == '2':
                test_get_messages()
            elif choice == '3':
                test_send_message()
            elif choice == '4':
                test_listener()
            elif choice == '5':
                print("\n开始全部测试...\n")
                test_session_list()
                input("\n按回车继续下一项...")
                test_get_messages()
                input("\n按回车继续下一项...")
                test_send_message()
                print("\n全部测试完成！")
            else:
                print("❌ 无效选择")
        except KeyboardInterrupt:
            print("\n\n测试中断")
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            import traceback
            traceback.print_exc()
        
        if choice != '4':  # 监听测试会阻塞，不需要暂停
            input("\n按回车返回菜单...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n退出")
