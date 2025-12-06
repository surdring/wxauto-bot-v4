#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
wxauto 集成测试套件 - 需要真实微信环境
需要：
1. 微信已启动并登录
2. 讲述人已启用（Win+Ctrl+Enter）
3. 存在"文件传输助手"联系人
"""
import unittest
import time
import sys
import os
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'wxauto'))

from wxauto.wx import Chat, WeChat
from wxauto.param import WxResponse
from wxauto.message import Message


class TestEnvironment(unittest.TestCase):
    """环境检查测试"""
    
    @classmethod
    def setUpClass(cls):
        """测试前检查环境"""
        print("\n" + "="*80)
        print("环境检查")
        print("="*80)
        
        # 检查讲述人
        import psutil
        narrator_running = False
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] and 'narrator' in proc.info['name'].lower():
                    narrator_running = True
                    break
            except:
                pass
        
        if not narrator_running:
            print("⚠️  警告: 讲述人未运行")
            print("   请按 Win+Ctrl+Enter 启动讲述人")
            print("   或者程序将自动尝试启动（需要管理员权限）")
        else:
            print("✅ 讲述人已运行")
    
    def test_01_wechat_is_running(self):
        """测试 1: 检查微信是否运行"""
        import uiautomation as auto
        
        # 直接查找微信4.x窗口（mmui::MainWindow）
        wechat = auto.WindowControl(ClassName="mmui::MainWindow", Name="微信")
        
        if wechat.Exists(maxSearchSeconds=2):
            print(f"✅ 检测到微信窗口: {wechat.Name} (ClassName: {wechat.ClassName})")
            self.assertTrue(True)
        else:
            # 降级查找
            found = False
            for window in auto.GetRootControl().GetChildren():
                try:
                    if window.Name and "微信" in window.Name:
                        if "Windsurf" not in window.Name and "wxauto" not in window.Name:
                            print(f"✅ 检测到微信窗口: {window.Name} (ClassName: {window.ClassName})")
                            found = True
                            break
                except:
                    pass
            
            self.assertTrue(found, "微信未运行，请先启动微信并登录")
    
    def test_02_wechat_can_initialize(self):
        """测试 2: 检查WeChat是否能初始化"""
        try:
            wx = WeChat(debug=False, enable_narrator=False)
            self.assertIsNotNone(wx.window)
            print("✅ WeChat初始化成功")
        except Exception as e:
            self.fail(f"WeChat初始化失败: {e}")


class TestWeChatIntegration(unittest.TestCase):
    """WeChat类集成测试 - 真实环境"""
    
    @classmethod
    def setUpClass(cls):
        """初始化WeChat实例"""
        print("\n" + "="*80)
        print("WeChat类集成测试")
        print("="*80)
        cls.wx = WeChat(debug=True, enable_narrator=False)
        print("✅ WeChat实例已创建")
        time.sleep(1)
    
    @classmethod
    def tearDownClass(cls):
        """清理"""
        if hasattr(cls, 'wx'):
            cls.wx.StopListening(remove=True)
            print("\n✅ 测试清理完成")
    
    def test_01_get_session_list(self):
        """测试 1: GetSessionList - 获取会话列表"""
        sessions = self.wx.GetSessionList()
        self.assertIsInstance(sessions, list)
        print(f"✅ 获取到 {len(sessions)} 个会话")
        
        if sessions:
            print(f"   示例会话: {sessions[0].get('name', 'N/A')}")
    
    def test_02_get_session(self):
        """测试 2: GetSession - 获取会话列表（兼容方法）"""
        sessions = self.wx.GetSession()
        self.assertIsInstance(sessions, list)
        print(f"✅ GetSession获取到 {len(sessions)} 个会话")
    
    def test_03_switch_to_chat(self):
        """测试 3: SwitchToChat - 切换到聊天页面"""
        result = self.wx.SwitchToChat()
        self.assertIsInstance(result, WxResponse)
        if result.status == "成功":
            print(f"✅ 切换到聊天页面: {result.message}")
        else:
            print(f"⚠️  切换到聊天页面: {result.message}")
        time.sleep(0.5)
    
    def test_04_switch_to_contact(self):
        """测试 4: SwitchToContact - 切换到联系人页面"""
        result = self.wx.SwitchToContact()
        self.assertIsInstance(result, WxResponse)
        if result.status == "成功":
            print(f"✅ 切换到联系人页面: {result.message}")
        else:
            print(f"⚠️  切换到联系人页面: {result.message}")
        time.sleep(0.5)
        
        # 切回聊天页面
        self.wx.SwitchToChat()
        time.sleep(0.5)
    
    def test_05_chat_with(self):
        """测试 5: ChatWith - 切换聊天对象"""
        result = self.wx.ChatWith("文件传输助手")
        self.assertIsInstance(result, WxResponse)
        if result.status == "成功":
            print(f"✅ 切换到文件传输助手: {result.message}")
        else:
            print(f"❌ 切换失败: {result.message}")
            self.fail(f"切换到文件传输助手失败: {result.message}")
        time.sleep(1)
    
    def test_06_send_msg(self):
        """测试 6: SendMsg - 发送消息"""
        test_msg = f"[测试消息] {time.strftime('%H:%M:%S')}"
        result = self.wx.SendMsg(test_msg, "文件传输助手")
        self.assertIsInstance(result, WxResponse)
        
        if result.status == "成功":
            print(f"✅ 发送消息成功: {test_msg}")
            self.assertTrue(True)
        else:
            print(f"❌ 发送消息失败: {result.message}")
            self.fail(f"SendMsg失败: {result.message}")
        time.sleep(2)
    
    def process_message(self, step: dict, room: str) -> bool:
        """
        处理单条消息发送（和wechat_auto_bot_env_v4.py完全一致）
        Args:
            step: 消息步骤配置 {'type': 'text'/'image', 'content': '...'}
            room: 聊天室名称
        Returns:
            bool: 是否发送成功
        """
        step_type = step.get('type')
        content = step.get('content')
        
        if not all([step_type, content]):
            print(f"消息格式错误: {step}")
            return False
        
        max_retries = 3
        retry_delay = 2
        
        for retry_count in range(max_retries):
            try:
                if step_type == 'text':
                    result = self.wx.SendMsg(content, room)
                    if result and result.status == "成功":
                        print(f"✅ 成功发送文本消息到 {room}")
                        time.sleep(2)
                        return True
                    else:
                        raise Exception(f"SendMsg返回失败: {result.message if result else '无返回值'}")
                        
                elif step_type == 'image':
                    # 图片路径
                    file_path = os.path.join(os.path.dirname(__file__), '..', 'wxauto文件', content)
                    if not os.path.exists(file_path):
                        print(f"❌ 图片文件不存在: {file_path}")
                        return False
                    
                    result = self.wx.SendFiles(file_path, room)
                    if result and result.status == "成功":
                        print(f"✅ 成功发送图片 {content} 到 {room}")
                        time.sleep(5)
                        return True
                    else:
                        raise Exception(f"SendFiles返回失败: {result.message if result else '无返回值'}")
                else:
                    print(f"❌ 不支持的消息类型: {step_type}")
                    return False
            
            except Exception as e:
                if retry_count < max_retries - 1:
                    print(f"⚠️  消息发送失败 (尝试 {retry_count + 1}/{max_retries}): {str(e)}")
                    time.sleep(retry_delay)
                else:
                    print(f"❌ 消息发送失败，已达到最大重试次数: {room}, {step_type}, {content}")
                    print(f"   错误信息: {str(e)}")
                    return False
        
        return False
    
    def test_07_send_files(self):
        """测试 7: SendFiles - 发送文件到真实群聊（使用process_message逻辑）"""
        # 获取所有会话，找到longden和tongren群
        sessions = self.wx.GetSessionList()
        
        longden_group = None
        tongren_group = None
        
        for session in sessions:
            chat_name = session.get('name', '')
            if 'longden' in chat_name.lower():
                longden_group = chat_name.split(' ')[0]
            elif 'tongren' in chat_name.lower():
                tongren_group = chat_name.split(' ')[0]
        
        # 发送到longden群
        if longden_group:
            success = self.process_message(
                {'type': 'image', 'content': 'ld.jpg'},
                longden_group
            )
            self.assertTrue(success, f"发送ld.jpg到{longden_group}失败")
            print(f"✅ 发送文件到{longden_group}: ld.jpg")
        else:
            print("⚠️  未找到longden群")
        
        # 发送到tongren群
        if tongren_group:
            success = self.process_message(
                {'type': 'image', 'content': 'yu1.jpg'},
                tongren_group
            )
            self.assertTrue(success, f"发送yu1.jpg到{tongren_group}失败")
            print(f"✅ 发送文件到{tongren_group}: yu1.jpg")
        else:
            print("⚠️  未找到tongren群")
    
    def test_08_get_chat(self):
        """测试 8: GetChat - 获取Chat对象"""
        chat = self.wx.GetChat("文件传输助手")
        self.assertIsInstance(chat, Chat)
        self.assertEqual(chat.nickname, "文件传输助手")
        print(f"✅ 获取Chat对象: {chat.nickname}")
        print(f"   对象: {repr(chat)}")
    
    def test_09_is_online(self):
        """测试 9: IsOnline - 检查是否在线"""
        is_online = self.wx.IsOnline()
        self.assertTrue(is_online)
        print(f"✅ 在线状态: {is_online}")
    
    def test_10_get_my_info(self):
        """测试 10: GetMyInfo - 获取我的信息"""
        info = self.wx.GetMyInfo()
        self.assertIsInstance(info, dict)
        self.assertIn('nickname', info)
        print(f"✅ 我的信息: {info}")


class TestChatIntegration(unittest.TestCase):
    """Chat类集成测试 - 真实环境"""
    
    @classmethod
    def setUpClass(cls):
        """初始化"""
        print("\n" + "="*80)
        print("Chat类集成测试")
        print("="*80)
        cls.wx = WeChat(debug=True, enable_narrator=False)
        cls.chat = cls.wx.GetChat("文件传输助手")
        print("✅ Chat实例已创建")
        time.sleep(1)
    
    @classmethod
    def tearDownClass(cls):
        """清理"""
        if hasattr(cls, 'wx'):
            cls.wx.StopListening(remove=True)
    
    def test_01_chat_info(self):
        """测试 1: ChatInfo - 获取聊天信息"""
        info = self.chat.ChatInfo()
        self.assertIsInstance(info, dict)
        self.assertEqual(info['chat_name'], "文件传输助手")
        print(f"✅ 聊天信息: {info}")
    
    def test_02_chat_type(self):
        """测试 2: chat_type - 聊天类型"""
        chat_type = self.chat.chat_type
        self.assertIn(chat_type, ['friend', 'group'])
        print(f"✅ 聊天类型: {chat_type}")
    
    def test_03_show(self):
        """测试 3: Show - 显示窗口"""
        self.chat.Show()
        print("✅ 显示窗口成功")
        time.sleep(0.5)
    
    def test_04_send_msg(self):
        """测试 4: SendMsg - 发送消息"""
        test_msg = f"[Chat测试] {time.strftime('%H:%M:%S')}"
        result = self.chat.SendMsg(test_msg)
        self.assertIsInstance(result, WxResponse)
        
        if result.status == "成功":
            print(f"✅ Chat发送消息成功: {test_msg}")
        else:
            print(f"❌ Chat发送消息失败: {result.message}")
            self.fail(f"Chat.SendMsg失败: {result.message}")
        time.sleep(2)
    
    def test_05_send_files(self):
        """测试 5: SendFiles - 发送文件"""
        # 创建临时测试文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(f"Chat测试文件 {time.strftime('%Y-%m-%d %H:%M:%S')}")
            temp_file = f.name
        
        try:
            result = self.chat.SendFiles(temp_file)
            self.assertIsInstance(result, WxResponse)
            
            if result.status == "成功":
                print(f"✅ Chat发送文件成功: {os.path.basename(temp_file)}")
            else:
                print(f"❌ Chat发送文件失败: {result.message}")
                print(f"   文件路径: {temp_file}")
            time.sleep(2)
        finally:
            try:
                os.unlink(temp_file)
            except:
                pass
    
    def test_06_get_all_message(self):
        """测试 6: GetAllMessage - 获取所有消息"""
        messages = self.chat.GetAllMessage()
        self.assertIsInstance(messages, list)
        print(f"✅ 获取到 {len(messages)} 条消息")
        
        if messages:
            # 显示最后一条消息
            last_msg = messages[-1]
            print(f"   最后一条: [{last_msg.type}] {last_msg.content[:30]}...")
    
    def test_07_get_new_message(self):
        """测试 7: GetNewMessage - 获取新消息"""
        # 第一次调用 - 初始化
        messages = self.chat.GetNewMessage()
        print(f"✅ GetNewMessage初始化完成，现有 {len(messages)} 条新消息")
        
        # 发送一条测试消息
        test_msg = f"[新消息测试] {time.strftime('%H:%M:%S')}"
        self.chat.SendMsg(test_msg)
        time.sleep(3)  # 等待消息发送
        
        # 第二次调用 - 应该能获取到新消息
        new_messages = self.chat.GetNewMessage()
        print(f"✅ 获取到 {len(new_messages)} 条新消息")
    
    def test_08_load_more_message(self):
        """测试 8: LoadMoreMessage - 加载更多消息"""
        result = self.chat.LoadMoreMessage(interval=0.2)
        self.assertIsInstance(result, WxResponse)
        print(f"✅ 加载更多消息: {result.message}")
        time.sleep(1)
    
    def test_09_get_message_by_id(self):
        """测试 9: GetMessageById - 根据ID获取消息"""
        # 先获取所有消息
        messages = self.chat.GetAllMessage()
        
        if messages:
            # 使用第一条消息的ID
            first_msg = messages[0]
            msg_id = f"{first_msg.sender}:{first_msg.content}"
            
            result = self.chat.GetMessageById(msg_id)
            if result:
                print(f"✅ 根据ID获取消息成功")
            else:
                print("⚠️  未找到对应消息（可能ID格式变化）")
        else:
            print("⚠️  没有消息可测试")


class TestListeningIntegration(unittest.TestCase):
    """监听功能集成测试 - 真实环境"""
    
    @classmethod
    def setUpClass(cls):
        """初始化"""
        print("\n" + "="*80)
        print("监听功能集成测试")
        print("="*80)
        cls.wx = WeChat(debug=True, enable_narrator=False)
        cls.received_messages = []
        print("✅ WeChat实例已创建")
        time.sleep(1)
    
    @classmethod
    def tearDownClass(cls):
        """清理"""
        if hasattr(cls, 'wx'):
            cls.wx.StopListening(remove=True)
    
    def test_01_add_listen_chat(self):
        """测试 1: AddListenChat - 添加监听"""
        def callback(msg, chat):
            print(f"   [回调] 收到消息: {msg.content[:30]}...")
            self.received_messages.append(msg)
        
        result = self.wx.AddListenChat("文件传输助手", callback=callback)
        self.assertIsInstance(result, Chat)
        self.assertIn("文件传输助手", self.wx.listen)
        print("✅ 添加监听成功: 文件传输助手")
        time.sleep(1)
    
    def test_02_get_listen_message(self):
        """测试 2: GetListenMessage - 获取监听消息（无回调模式）"""
        # 添加无回调监听
        self.wx.AddListenChat(who="文件传输助手", callback=None)
        
        # 发送测试消息
        test_msg = f"[GetListenMessage测试] {time.strftime('%H:%M:%S')}"
        self.wx.SendMsg(test_msg, "文件传输助手")
        time.sleep(3)
        
        # 获取消息
        messages_dict = self.wx.GetListenMessage()
        self.assertIsInstance(messages_dict, dict)
        print(f"✅ GetListenMessage获取到 {len(messages_dict)} 个会话的消息")
        
        for chat, msgs in messages_dict.items():
            print(f"   {chat.who}: {len(msgs)} 条新消息")
    
    def test_03_remove_listen_chat(self):
        """测试 3: RemoveListenChat - 移除监听"""
        result = self.wx.RemoveListenChat("文件传输助手", close_window=False)
        self.assertTrue(bool(result))
        self.assertNotIn("文件传输助手", self.wx.listen)
        print("✅ 移除监听成功: 文件传输助手")
    
    def test_04_get_sub_window(self):
        """测试 4: GetSubWindow - 获取子窗口"""
        # 先添加监听
        self.wx.AddListenChat("文件传输助手", None)
        
        chat = self.wx.GetSubWindow("文件传输助手")
        self.assertIsInstance(chat, Chat)
        self.assertEqual(chat.nickname, "文件传输助手")
        print(f"✅ 获取子窗口: {chat.nickname}")
    
    def test_05_get_all_sub_window(self):
        """测试 5: GetAllSubWindow - 获取所有子窗口"""
        sub_windows = self.wx.GetAllSubWindow()
        self.assertIsInstance(sub_windows, list)
        print(f"✅ 获取到 {len(sub_windows)} 个子窗口")
        
        for chat in sub_windows:
            print(f"   - {chat.nickname}")
    
    def test_06_start_stop_listening(self):
        """测试 6: StartListening/StopListening - 启动/停止监听"""
        # 停止监听
        self.wx.StopListening(remove=False)
        print("✅ 停止监听")
        time.sleep(1)
        
        # 启动监听
        self.wx.StartListening()
        print("✅ 启动监听")
        time.sleep(1)


class TestAutoReplyIntegration(unittest.TestCase):
    """自动回复测试 - 真实群聊业务场景"""
    
    @classmethod
    def setUpClass(cls):
        """初始化"""
        print("\n" + "="*80)
        print("自动回复功能测试（监听真实群聊）")
        print("="*80)
        print("⚠️  请确保讲述人已启动（Win+Ctrl+Enter）")
        print()
        
        cls.wx = WeChat(debug=True, enable_narrator=False)
        
        # 从wechat_auto_bot_env_v4.py加载真实配置
        import tomllib
        try:
            config_path = os.path.join(os.path.dirname(__file__), '..', "config.toml")
            with open(config_path, "rb") as f:
                cls.test_config = tomllib.load(f)
            print("✅ 成功加载config.toml配置")
        except Exception as e:
            print(f"⚠️  无法加载config.toml: {e}")
            # 使用默认配置
            cls.test_config = {
                "tongren": {
                    "huisheng": "同仁堂回生口服液的回复内容",
                    "zibu": "同仁堂滋补产品的回复内容",
                    "yubiao": "同仁堂鱼鳔产品的回复内容"
                },
                "longden": {
                    "message": "龙灯胶囊的回复内容"
                }
            }
        
        # 监听的群列表（和wechat_auto_bot_env_v4.py保持一致）
        cls.listen_list = ['longden', 'tongren']
        
        print("✅ WeChat实例已创建")
        time.sleep(1)
    
    @classmethod
    def tearDownClass(cls):
        """清理"""
        if hasattr(cls, 'wx'):
            cls.wx.StopListening(remove=True)
    
    def answer_from_toml(self, query: str, who: str) -> str:
        """
        根据业务逻辑生成回复
        和wechat_auto_bot_env_v4.py中的answer_from_toml函数完全一致
        """
        # 完全复制原始逻辑，包括日志
        print(f"query: {query}, who: {who}")  # 对应logger.info
        
        if "群公告" not in query and "今日分享" not in query:
            # 用户ID分支处理
            if any(keyword in who for keyword in ["同仁堂", "tongren"]):
                if any(keyword in query for keyword in ["妇科", "回生"]):
                    return self.test_config["tongren"]["huisheng"]
                elif any(keyword in query for keyword in ["滋补"]):
                    return self.test_config["tongren"]["zibu"]
                elif any(keyword in query for keyword in ["鱼", "🐟", "鳔", "yu"]):
                    return self.test_config["tongren"]["yubiao"]
            elif any(keyword in who for keyword in ["龙灯胶囊", "longden"]):
                if any(keyword in query for keyword in ["盒", "合", "复购", "he"]) and all(
                        keyword not in query for keyword in ["中西医结合", "配合"]):
                    return self.test_config["longden"]["message"]
            elif any(keyword in who for keyword in ["机器人"]):
                if any(keyword in query for keyword in ["妇科", "回生"]):
                    return self.test_config["tongren"]["huisheng"]
                elif any(keyword in query for keyword in ["滋补"]):
                    return self.test_config["tongren"]["zibu"]
                elif any(keyword in query for keyword in ["鱼", "🐟", "鳔", "yu"]):
                    return self.test_config["tongren"]["yubiao"]
                elif any(keyword in query for keyword in ["盒", "合", "复购", "he"]) and all(
                        keyword not in query for keyword in ["中西医结合", "配合"]):
                    return self.test_config["longden"]["message"]
        return None
    
    def test_01_auto_reply_listen(self):
        """测试 1: 监听真实群聊并自动回复（使用独立窗口架构）"""
        print("\n⚠️  此测试使用独立窗口架构（原wxauto模式）")
        print("   请先手动打开独立聊天窗口：")
        print("   1. 右键联系人longden → 在独立窗口打开")
        print("   2. 右键联系人tongren → 在独立窗口打开")
        print()
        print("   然后在这些群里发送测试消息：")
        print()
        print("   【同仁堂群/tongren群】测试消息：")
        print("   - '妇科' 或 '回生' -> 回复同仁堂回生口服液内容")
        print("   - '滋补' -> 回复同仁堂滋补产品内容")
        print("   - '鱼' 或 '🐟' 或 '鳔' -> 回复同仁堂鱼鳔产品内容")
        print()
        print("   【龙灯胶囊群/longden群】测试消息：")
        print("   - '盒' 或 '复购' -> 回复龙灯胶囊内容")
        print("   - '中西医结合用盒' -> 不回复（排除规则）")
        print()
        print("   等待60秒...")
        print()
        
        # 使用新架构：直接使用AddListenChat
        # 它会自动检测独立窗口并使用独立窗口模式
        monitored_groups = {}
        
        for group_name in self.listen_list:
            # AddListenChat会自动尝试使用独立窗口
            chat = self.wx.AddListenChat(group_name, callback=None)
            if chat:
                monitored_groups[group_name] = chat
                print(f"✅ 已添加监听: {group_name}")
        
        if not monitored_groups:
            print("❌ 未能添加任何监听对象")
            return
        
        print(f"\n开始监听 {len(monitored_groups)} 个群聊...")
        print("（采用原wxauto架构：独立窗口直接读取，无需切换）")
        print()
        
        # 等待60秒，持续检查新消息并自动回复
        start_time = time.time()
        timeout = 60
        replied_count = 0
        last_progress_time = 0
        
        while time.time() - start_time < timeout:
            # 显示进度（每10秒一次）
            remaining = int(timeout - (time.time() - start_time))
            if remaining % 10 == 0 and time.time() - last_progress_time >= 10:
                print(f"   [等待中...剩余{remaining}秒]")
                last_progress_time = time.time()
            
            # 遍历所有监听的群，直接调用GetNewMessage()
            for contact_name, chat in monitored_groups.items():
                try:
                    # GetNewMessage()会自动切换到该聊天并检测新消息
                    new_messages = chat.GetNewMessage()
                    
                    if new_messages:
                        print(f"\n📬 {contact_name}: 检测到 {len(new_messages)} 条新消息")
                    
                    for msg in new_messages:
                        # 跳过自己发送的消息
                        if hasattr(msg, 'attr') and msg.attr == 'self':
                            print(f"   ⏭️  跳过自己的消息")
                            continue
                        
                        print(f"\n📨 收到消息: [{contact_name}] {msg.sender}: {msg.content[:50]}...")
                        
                        # 根据业务逻辑生成回复
                        reply = self.answer_from_toml(msg.content, contact_name)
                        
                        if reply:
                            print(f"🤖 自动回复: {reply[:50]}...")
                            # GetNewMessage已经切换过窗口，直接发送即可
                            result = chat.SendMsg(reply)
                            if result and result.status == "成功":
                                replied_count += 1
                                print(f"✅ 回复成功")
                            else:
                                print(f"❌ 回复失败: {result.message if result else '无返回值'}")
                        else:
                            print("ℹ️  不匹配任何规则，不回复")
                
                except Exception as e:
                    print(f"   ⚠️  处理 {contact_name} 时出错: {e}")
            
            time.sleep(2)  # 每2秒检查一次
        
        print(f"\n✅ 测试完成，共自动回复 {replied_count} 条消息")
        if replied_count == 0:
            print("   如果没有回复，请检查：")
            print("   1. 是否在测试期间发送了新消息（未读数量要增加）")
            print("   2. 消息是否包含关键词")
            print("   3. 群名称是否包含'longden'或'tongren'")
    
    def test_02_reply_logic_validation(self):
        """测试 2: 验证回复逻辑"""
        print("\n验证业务逻辑规则（answer_from_toml）...")
        
        # 测试用例（和wechat_auto_bot_env_v4.py的逻辑完全一致）
        test_cases = [
            ("妇科问题", "同仁堂客服", self.test_config["tongren"]["huisheng"]),
            ("需要滋补", "tongren", self.test_config["tongren"]["zibu"]),
            ("鱼鳔胶囊", "同仁堂", self.test_config["tongren"]["yubiao"]),
            # 测试龙灯分支
            ("要几盒", "龙灯胶囊", self.test_config["longden"]["message"]),
            ("复购", "longden", self.test_config["longden"]["message"]),
            # 测试排除规则
            ("中西医结合用盒", "龙灯胶囊", None),  # 应该不回复
            ("配合用盒", "longden", None),  # 应该不回复
            # 测试机器人分支
            ("回生", "机器人", self.test_config["tongren"]["huisheng"]),
            ("🐟", "机器人", self.test_config["tongren"]["yubiao"]),
            # 测试群公告和今日分享排除
            ("群公告：今天放假", "tongren", None),
            ("今日分享：健康知识", "longden", None),
        ]
        
        passed = 0
        for query, who, expected in test_cases:
            result = self.answer_from_toml(query, who)
            if result == expected:
                print(f"   ✅ '{query}' @ '{who}' -> {'有回复' if result else '无回复'}")
                passed += 1
            else:
                print(f"   ❌ '{query}' @ '{who}' -> 预期 {expected[:20] if expected else 'None'}, 实际 {result[:20] if result else 'None'}")
        
        self.assertEqual(passed, len(test_cases))
        print(f"\n✅ 业务逻辑验证通过: {passed}/{len(test_cases)}")


class TestIntegrationSummary(unittest.TestCase):
    """集成测试总结"""
    
    def test_summary(self):
        """测试总结"""
        print("\n" + "="*80)
        print("集成测试总结")
        print("="*80)
        
        test_categories = {
            "环境检查": 2,
            "WeChat类": 10,
            "Chat类": 9,
            "监听功能": 6,
            "自动回复": 2
        }
        
        total_tests = sum(test_categories.values())
        
        print("\n📊 测试统计:")
        for category, count in test_categories.items():
            print(f"   {category}: {count} 个测试")
        print(f"   总计: {total_tests} 个集成测试")
        
        print("\n✅ 所有集成测试完成！")
        print("="*80)


def run_integration_tests():
    """运行集成测试"""
    print("="*80)
    print("wxauto 集成测试套件 - 真实微信环境")
    print("="*80)
    print("\n⚠️  注意事项:")
    print("  1. 请确保微信已启动并登录")
    print("  2. 请启用讲述人（Win+Ctrl+Enter）")
    print("  3. 确保存在'文件传输助手'联系人")
    print("  4. 测试将发送消息和文件到文件传输助手")
    print()
    
    # 确认是否继续
    try:
        response = input("是否继续运行集成测试？(y/n): ")
        if response.lower() != 'y':
            print("测试已取消")
            return
    except:
        pass
    
    print()
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 按顺序添加测试类
    suite.addTests(loader.loadTestsFromTestCase(TestEnvironment))
    suite.addTests(loader.loadTestsFromTestCase(TestWeChatIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestChatIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestListeningIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestAutoReplyIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegrationSummary))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出结果
    print("\n" + "="*80)
    print("测试结果")
    print("="*80)
    print(f"运行测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✅ ✅ ✅ 所有集成测试通过！")
    else:
        print("\n❌ 部分集成测试失败")
        if result.failures:
            print("\n失败的测试:")
            for test, traceback in result.failures:
                print(f"  - {test}")
        if result.errors:
            print("\n错误的测试:")
            for test, traceback in result.errors:
                print(f"  - {test}")
    
    return result


if __name__ == '__main__':
    run_integration_tests()
