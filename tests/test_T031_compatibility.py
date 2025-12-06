"""
T031 兼容性测试 - 验证业务脚本所有API正常工作

测试内容：
1. WeChat() 初始化
2. SendMsg() 发送消息
3. AddListenChat() 添加监听
4. GetSession() 获取会话
5. 消息回调机制
6. 验证业务脚本无需修改即可运行
"""

import os
import sys
import time
import logging
from datetime import datetime

# 添加wxauto路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)

from wxauto import WeChat, WxParam

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class T031CompatibilityTest:
    """T031 兼容性测试"""
    
    def __init__(self):
        self.test_results = {}
        self.message_count = 0
        self.running = True
        
    def test_1_initialization(self):
        """测试1: WeChat初始化"""
        logger.info("=" * 60)
        logger.info("测试1: WeChat初始化")
        logger.info("=" * 60)
        
        try:
            self.wx = WeChat()
            logger.info(f"✅ 初始化成功，当前登录：{self.wx.nickname}")
            self.test_results['initialization'] = 'PASS'
            return True
        except Exception as e:
            logger.error(f"❌ 初始化失败: {e}")
            self.test_results['initialization'] = 'FAIL'
            return False
    
    def test_2_get_session(self):
        """测试2: GetSession获取会话列表"""
        logger.info("=" * 60)
        logger.info("测试2: GetSession获取会话列表")
        logger.info("=" * 60)
        
        try:
            sessions = self.wx.GetSession()
            if sessions:
                logger.info(f"✅ 获取到 {len(sessions)} 个会话")
                for i, session in enumerate(sessions[:3]):
                    logger.info(f"  会话{i+1}: {session}")
                self.test_results['get_session'] = 'PASS'
                return True
            else:
                logger.warning("⚠️ 会话列表为空")
                self.test_results['get_session'] = 'WARN'
                return True
        except Exception as e:
            logger.error(f"❌ 获取会话失败: {e}")
            self.test_results['get_session'] = 'FAIL'
            return False
    
    def test_3_send_message(self):
        """测试3: SendMsg发送消息"""
        logger.info("=" * 60)
        logger.info("测试3: SendMsg发送消息")
        logger.info("=" * 60)
        
        test_contact = 'longden'  # 监听列表中的联系人
        test_message = f"[T031测试] {datetime.now().strftime('%H:%M:%S')}"
        
        try:
            self.wx.SendMsg(test_message, test_contact)
            logger.info(f"✅ 消息发送成功: {test_message}")
            self.test_results['send_message'] = 'PASS'
            return True
        except Exception as e:
            logger.error(f"❌ 消息发送失败: {e}")
            self.test_results['send_message'] = 'FAIL'
            return False
    
    def message_callback(self, msg, chat):
        """测试用消息回调"""
        try:
            who = chat.who
            msg_type = msg.type
            content = getattr(msg, 'content', '')
            sender = getattr(msg, 'sender', '')
            
            self.message_count += 1
            
            logger.info(f"[回调触发] 来自: {who}, 类型: {msg_type}")
            if msg_type == 'text':
                logger.info(f"  内容: {content[:50]}...")
            
            # 测试命令
            if msg_type == 'text':
                if "!t031stop" in content:
                    logger.info("收到停止命令")
                    self.running = False
                    return
                
                # 测试自动回复
                if "[T031测试]" in content:
                    reply = f"[T031回复] 收到消息，时间：{datetime.now().strftime('%H:%M:%S')}"
                    try:
                        chat.SendMsg(reply)
                        logger.info(f"✅ 自动回复成功: {reply}")
                    except Exception as e:
                        logger.error(f"❌ 自动回复失败: {e}")
            
        except Exception as e:
            logger.error(f"❌ 回调处理错误: {e}")
    
    def test_4_add_listen(self):
        """测试4: AddListenChat添加监听"""
        logger.info("=" * 60)
        logger.info("测试4: AddListenChat添加监听")
        logger.info("=" * 60)
        
        listen_list = ['longden', 'tongren']
        
        try:
            for contact in listen_list:
                self.wx.AddListenChat(contact, self.message_callback)
                logger.info(f"✅ 已添加监听: {contact}")
            
            self.test_results['add_listen'] = 'PASS'
            return True
        except Exception as e:
            logger.error(f"❌ 添加监听失败: {e}")
            self.test_results['add_listen'] = 'FAIL'
            return False
    
    def test_5_listen_and_callback(self):
        """测试5: 监听和回调机制"""
        logger.info("=" * 60)
        logger.info("测试5: 监听和回调机制")
        logger.info("=" * 60)
        logger.info("等待30秒接收消息，发送消息到监听的群触发回调...")
        logger.info("发送 '!t031stop' 可提前结束测试")
        
        start_time = time.time()
        timeout = 30
        
        try:
            while self.running and (time.time() - start_time < timeout):
                time.sleep(1)
                
            logger.info(f"✅ 监听期间收到 {self.message_count} 条消息")
            
            if self.message_count > 0:
                self.test_results['listen_callback'] = 'PASS'
            else:
                logger.warning("⚠️ 未收到任何消息，可能监听对象无新消息")
                self.test_results['listen_callback'] = 'WARN'
            
            return True
        except Exception as e:
            logger.error(f"❌ 监听测试失败: {e}")
            self.test_results['listen_callback'] = 'FAIL'
            return False
    
    def print_summary(self):
        """打印测试总结"""
        logger.info("=" * 60)
        logger.info("T031 兼容性测试总结")
        logger.info("=" * 60)
        
        total = len(self.test_results)
        passed = sum(1 for v in self.test_results.values() if v == 'PASS')
        warned = sum(1 for v in self.test_results.values() if v == 'WARN')
        failed = sum(1 for v in self.test_results.values() if v == 'FAIL')
        
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result == 'PASS' else ("⚠️ WARN" if result == 'WARN' else "❌ FAIL")
            logger.info(f"  {test_name}: {status}")
        
        logger.info("=" * 60)
        logger.info(f"总计: {total} 项测试")
        logger.info(f"通过: {passed} 项")
        if warned > 0:
            logger.info(f"警告: {warned} 项")
        if failed > 0:
            logger.info(f"失败: {failed} 项")
        
        if failed == 0:
            logger.info("🎉 所有核心功能测试通过！业务脚本可直接运行")
            return True
        else:
            logger.warning("⚠️ 部分测试失败，需要修复")
            return False
    
    def run(self):
        """运行完整测试"""
        logger.info("开始 T031 兼容性测试...")
        logger.info("")
        
        # 按顺序执行测试
        if not self.test_1_initialization():
            logger.error("初始化失败，无法继续测试")
            return False
        
        time.sleep(1)
        
        self.test_2_get_session()
        time.sleep(1)
        
        self.test_3_send_message()
        time.sleep(2)
        
        self.test_4_add_listen()
        time.sleep(1)
        
        self.test_5_listen_and_callback()
        
        # 打印总结
        logger.info("")
        success = self.print_summary()
        
        return success


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("T031 兼容性测试")
    logger.info("测试业务脚本 wechat_auto_bot_env_v4.py 使用的所有API")
    logger.info("=" * 60)
    logger.info("")
    
    test = T031CompatibilityTest()
    success = test.run()
    
    sys.exit(0 if success else 1)
