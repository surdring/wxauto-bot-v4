"""
最小可行示例：接收消息
目标：验证如何正确获取新消息
"""
import uiautomation as auto
import time

def test_get_messages():
    """测试获取消息"""
    print("\n" + "="*70)
    print("最小测试：获取微信消息")
    print("="*70)
    
    # 1. 找到微信窗口（微信4.x使用mmui::MainWindow）
    print("\n步骤1: 查找微信窗口...")
    
    # 直接使用mmui::MainWindow（基于实际经验）
    wechat = auto.WindowControl(ClassName="mmui::MainWindow", Name="微信")
    
    if wechat.Exists(maxSearchSeconds=2):
        print(f"✅ 找到微信窗口: {wechat.Name} (ClassName: {wechat.ClassName})")
    else:
        # 降级：搜索包含"微信"的窗口
        print("  未找到标准窗口，尝试搜索...")
        for window in auto.GetRootControl().GetChildren():
            if window.Name and "微信" in window.Name:
                wechat = window
                print(f"✅ 找到微信窗口: {window.Name} (ClassName: {window.ClassName})")
                break
        else:
            print("\n❌ 未找到微信窗口，请检查微信是否运行并登录")
            return
    
    # 2. 先打开一个聊天窗口（文件传输助手）
    print("\n步骤2: 打开文件传输助手聊天窗口...")
    try:
        # 查找会话列表
        session_list = wechat.ListControl(AutomationId="session_list")
        if session_list.Exists(0):
            # 查找文件传输助手
            for item in session_list.GetChildren():
                if item.Name and "文件传输助手" in item.Name:
                    print(f"  找到文件传输助手，点击打开...")
                    item.Click()
                    time.sleep(1)
                    print(f"  ✅ 已打开聊天窗口")
                    break
            else:
                print("  ⚠️  未找到文件传输助手，使用当前聊天窗口")
        else:
            print("  ⚠️  未找到会话列表，使用当前聊天窗口")
    except Exception as e:
        print(f"  ⚠️  打开聊天窗口失败: {e}")
    
    # 3. 查找消息列表控件
    print("\n步骤3: 查找消息列表...")
    
    msgbox = None
    
    # 根据探索工具集的发现，使用AutomationId查找
    print("  尝试方式1: ListControl(AutomationId='chat_message_list')")
    msgbox = wechat.ListControl(AutomationId="chat_message_list")
    if msgbox.Exists(0):
        print(f"  ✅ 方式1成功")
        print(f"     ClassName: {msgbox.ClassName}")
        print(f"     Name: {msgbox.Name}")
    else:
        print("  ❌ 方式1失败")
        
        # 方式2: 使用ClassName
        print("  尝试方式2: ListControl(ClassName='mmui::RecyclerListView')")
        msgbox = wechat.ListControl(ClassName="mmui::RecyclerListView")
        if msgbox.Exists(0):
            print(f"  ✅ 方式2成功")
        else:
            print("  ❌ 方式2失败")
            
            # 方式3: 使用Name
            print("  尝试方式3: ListControl(Name='消息')")
            msgbox = wechat.ListControl(Name='消息')
            if msgbox.Exists(0):
                print(f"  ✅ 方式3成功")
            else:
                print("\n❌ 所有方式都失败")
                print("\n提示：可能需要先打开一个聊天窗口")
                print("\n尝试查找所有ListControl:")
                try:
                    # WalkControl返回生成器，需要正确使用
                    found_lists = []
                    for ctrl in wechat.GetChildren():
                        try:
                            if ctrl.ControlType == auto.ControlType.ListControl:
                                found_lists.append(ctrl)
                                print(f"  - ClassName={ctrl.ClassName}, Name={ctrl.Name}, AutomationId={ctrl.AutomationId}")
                        except:
                            pass
                    
                    if not found_lists:
                        print("  未找到任何ListControl")
                        print("\n建议：请先在微信中打开一个聊天窗口，然后重新运行此测试")
                except Exception as e:
                    print(f"  查找失败: {e}")
                return
    
    children = msgbox.GetChildren()
    print(f"✅ 找到消息列表，当前有 {len(children)} 条消息")
    
    # 4. 获取当前消息
    print("\n" + "="*70)
    print("步骤4: 获取当前消息")
    print("="*70)
    
    messages = msgbox.GetChildren()
    print(f"\n共 {len(messages)} 条消息\n")
    
    for idx, msg in enumerate(messages[-10:], 1):  # 只显示最后10条
        try:
            msg_class = msg.ClassName
            
            # 尝试多种方式获取消息内容
            content = None
            
            # 方式1: Name属性（最常见）
            if msg.Name:
                content = msg.Name
            
            # 方式2: GetValuePattern
            if not content:
                try:
                    content = msg.GetValuePattern().Value
                except:
                    pass
            
            # 方式3: 查找子TextControl
            if not content:
                try:
                    for child in msg.GetChildren():
                        if child.ControlType == auto.ControlType.TextControl and child.Name:
                            content = child.Name
                            break
                except:
                    pass
            
            if not content:
                content = "[无内容]"
            
            # 截断长内容
            display_content = content[:80] if len(content) > 80 else content
            print(f"{idx}. [{msg_class}]")
            print(f"    {display_content}")
            
        except Exception as e:
            print(f"{idx}. ❌ 解析失败: {e}")
    
    # 5. 测试新消息检测（监听会话列表）
    print("\n" + "="*70)
    print("步骤5: 新消息检测测试（监听会话列表的变化）")
    print("="*70)
    
    # 查找会话列表
    print("\n查找会话列表...")
    session_list = wechat.ListControl(AutomationId="session_list")
    if not session_list.Exists(0):
        print("❌ 未找到会话列表")
        return
    print(f"✅ 找到会话列表")
    
    # 获取初始会话状态
    def get_sessions_info():
        """获取所有会话的信息"""
        sessions = {}
        for item in session_list.GetChildren():
            name = item.Name
            if name:
                # 检查是否有"未读"标记
                has_unread = "条未读" in name
                sessions[name] = {
                    'name': name,
                    'has_unread': has_unread
                }
        return sessions
    
    initial_sessions = get_sessions_info()
    print(f"\n初始会话数: {len(initial_sessions)}")
    print("\n初始会话状态:")
    for idx, (key, info) in enumerate(initial_sessions.items(), 1):
        status = "🔴 未读" if info['has_unread'] else "✅ 已读"
        print(f"  {idx}. {status} | {info['name'][:60]}")
    
    print("\n等待30秒，请在任意群或联系人发送消息...")
    
    for i in range(30):
        time.sleep(1)
        
        # 重新获取会话列表
        current_sessions = get_sessions_info()
        
        # 检查是否有新的未读会话
        new_unread = []
        for key, info in current_sessions.items():
            if info['has_unread']:
                # 检查是否是新出现的未读
                if key not in initial_sessions or not initial_sessions[key]['has_unread']:
                    new_unread.append(info)
        
        if new_unread:
            print(f"\n✅ 检测到 {len(new_unread)} 个新未读会话！")
            for session in new_unread:
                print(f"\n  📨 新消息来自: {session['name']}")
                
                # 尝试提取联系人名称和未读数
                parts = session['name'].split()
                if parts:
                    contact_name = parts[0]
                    print(f"     联系人: {contact_name}")
                    
                    # 检查未读数
                    for part in parts:
                        if "条未读" in part:
                            print(f"     未读消息: {part}")
            
            break
        
        if (i + 1) % 5 == 0:
            print(f"  {30 - i - 1}秒...")
    else:
        print("\n⚠️  未检测到新消息")
        print("\n最终会话状态:")
        final_sessions = get_sessions_info()
        for idx, (key, info) in enumerate(final_sessions.items(), 1):
            status = "🔴 未读" if info['has_unread'] else "✅ 已读"
            print(f"  {idx}. {status} | {info['name'][:60]}")

if __name__ == "__main__":
    test_get_messages()
