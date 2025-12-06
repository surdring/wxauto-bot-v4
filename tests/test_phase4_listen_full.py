"""
Phase 4 完整监听功能测试
基于业务代码 wechat_auto_bot_env_v4.py 完整复现

python test_phase4_listen_full.py

cd d:\develop\python\小龙\wxauto-bot-v4
python scripts\clear_cache.py
python tests\test_phase4_listen_full.py

测试内容：
- T016: 监听列表管理（AddListenChat/RemoveListenChat）
- T017: 监听循环（消息接收、callback触发）
- T018: 窗口健康检查
- T019: callback中的自动回复（包含answer_from_toml业务逻辑）
- T020: 单对象监听
- T021: 多对象监听

监听对象：
- longden（龙灯胶囊群）
- tongren（同仁堂群）

功能特性：
1. 完整复现 answer_from_toml 业务逻辑
2. 基于 config.toml 配置的关键词自动回复
3. 支持测试命令：!test, !count, !stop

使用说明：
1. 确保微信4.x已登录
2. 确保启动Windows讲述人（Win+Ctrl+Enter）
3. 确保 config.toml 配置文件存在（用于自动回复）
4. 运行脚本后，向监听的群发送消息，观察自动回复
"""

import os
import sys
import time
import logging
from datetime import datetime
import tomllib

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)

from wxauto import WeChat, WxParam

# 🔍 诊断代码：验证msg.py是否加载了最新修改
from wxauto.msgs import msg
print("\n" + "="*80)
print("🔍 [诊断] 代码加载验证")
print("="*80)
print(f"msg.py路径: {msg.__file__}")
print(f"TEXT_MSG_CONTROL_NUM: {msg.MESSAGE_ATTRS.TEXT_MSG_CONTROL_NUM}")
print(f"是否包含7: {7 in msg.MESSAGE_ATTRS.TEXT_MSG_CONTROL_NUM}")
print(f"是否包含13: {13 in msg.MESSAGE_ATTRS.TEXT_MSG_CONTROL_NUM}")
print("="*80 + "\n")

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_phase4.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ListenTest:
    """监听功能测试类"""
    
    def __init__(self):
        """初始化微信客户端"""
        logger.info("=" * 60)
        logger.info("Phase 4 监听功能测试开始")
        logger.info("=" * 60)
        
        try:
            logger.info("正在初始化微信客户端...")
            self.wx = WeChat()
            logger.info(f"✅ 微信客户端初始化成功，当前登录：{self.wx.nickname}")
        except Exception as e:
            logger.error(f"❌ 微信客户端初始化失败: {str(e)}")
            raise
        
        self.my_nickname = self.wx.nickname
        self.running = True
        
        # 监听列表配置（根据实际情况修改）
        self.listen_list = [
            'longden',        # 龙灯胶囊群
            'tongren',        # 同仁堂群
        ]
        
        # 消息计数器
        self.message_count = {}
        for contact in self.listen_list:
            self.message_count[contact] = 0
        
        # 加载配置文件
        self.config = None
        try:
            config_path = os.path.join(project_root, "config.toml")
            if os.path.exists(config_path):
                with open(config_path, "rb") as f:
                    self.config = tomllib.load(f)
                logger.info("✅ 成功加载 config.toml 配置")
            else:
                logger.warning(f"⚠️  配置文件不存在: {config_path}")
        except Exception as e:
            logger.warning(f"⚠️  加载配置文件失败: {str(e)}")
    
    def message_callback(self, msg, chat):
        """消息回调函数 - 核心测试点
        
        测试要点：
        1. callback是否被正确触发
        2. msg和chat对象是否正确传递
        3. 消息属性是否可访问（type, content, sender, attr）
        4. chat.SendMsg是否可用
        """
        try:
            who = chat.who
            msg_type = msg.type
            msg_attr = msg.attr
            content = getattr(msg, 'content', '')
            sender = getattr(msg, 'sender', '')
            
            # T017测试点：消息接收和callback触发
            self.message_count[who] = self.message_count.get(who, 0) + 1
            
            # 记录收到的消息
            logger.info("─" * 60)
            logger.info(f"[✅ callback触发] 第{self.message_count[who]}次")
            logger.info(f"  来自: {who}")
            logger.info(f"  发送者: {sender}")
            logger.info(f"  消息类型: {msg_type}")
            logger.info(f"  消息属性: {msg_attr}")
            
            # 🔍 调试：显示完整的消息对象信息
            logger.info(f"  [调试] msg对象: {msg}")
            logger.info(f"  [调试] content属性: {repr(content)}")
            logger.info(f"  [调试] msg.type: {msg.type}")
            logger.info(f"  [调试] msg所有属性: {dir(msg)}")
            
            if msg_type == 'text':
                logger.info(f"  内容: {content[:100]}...")
            elif msg_type == 'image':
                logger.info(f"  [图片消息]")
            elif msg_type == 'file':
                logger.info(f"  [文件消息]")
            else:
                logger.info(f"  [其他类型消息] content: {content[:100] if content else '无内容'}...")
            
            # T019测试点：在callback中发送回复
            logger.info(f"  [判断] 消息类型: {msg_type}, 发送者: {sender}")
            
            # 判断是否是自己发的消息（多种可能的值）
            # sender可能是：'self', 'base', '机器人昵称', 等
            is_self_message = (
                sender == 'self' or 
                sender == 'base' or
                sender == msg_attr or  # 有时sender和attr相同表示自己
                '机器人' in sender  # 排除包含"机器人"关键词的发送者
            )
            
            logger.info(f"  [判断] 是否为自己的消息: {is_self_message}")
            
            if msg_type == 'text' and not is_self_message:
                # 测试命令
                if content.strip() == "!test":
                    reply = f"收到测试命令！当前时间：{datetime.now().strftime('%H:%M:%S')}"
                    logger.info(f"  [测试] 准备回复: {reply}")
                    
                    try:
                        # 使用chat对象发送消息（T019核心测试点）
                        # ⚠️ 微信4.x限制：无法获取发送者昵称，不支持@功能
                        result = chat.SendMsg(reply)
                        logger.info(f"  [✅ 自动回复成功] 结果: {result}")
                    except Exception as e:
                        logger.error(f"  [❌ 自动回复失败] {e}")
                
                # 停止命令
                elif content.strip() == "!stop":
                    logger.info(f"  [收到停止命令]")
                    self.stop()
                    return
                
                # 统计命令
                elif content.strip() == "!count":
                    total = sum(self.message_count.values())
                    reply = f"监听统计：总消息数 {total}，详情 {self.message_count}"
                    chat.SendMsg(reply)
                    logger.info(f"  [统计] {reply}")
                
                # 业务逻辑：使用 answer_from_toml 自动回复
                else:
                    # 排除特定发送者（避免机器人互相回复）
                    keywords = ["李敏", "张杨", "孙超"]
                    if all(keyword not in sender for keyword in keywords):
                        reply = self.answer_from_toml(content, who)
                        if reply is not None:
                            try:
                                # ⚠️ 微信4.x限制：无法获取发送者昵称，不支持@功能
                                chat.SendMsg(reply)
                                logger.info(f"  [✅ toml自动回复] 已回复: {reply[:50]}...")
                            except Exception as e:
                                logger.error(f"  [❌ toml自动回复失败] {e}")
            
            logger.info("─" * 60)
            
        except Exception as e:
            logger.error(f"❌ 消息处理过程中发生错误: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
    
    def answer_from_toml(self, query, who):
        """从配置文件获取自动回复内容
        
        Args:
            query: 用户消息内容
            who: 发送消息的群/联系人
            
        Returns:
            str: 回复内容，如果没有匹配则返回None
        """
        if self.config is None:
            return None
        
        logger.info(f"[toml查询] query: {query}, who: {who}")
        
        # 过滤掉群公告和今日分享
        if "群公告" in query or "今日分享" in query:
            return None
        
        # 同仁堂 tongren 分支处理
        if any(keyword in who for keyword in ["同仁堂", "tongren"]):
            if any(keyword in query for keyword in ["妇科", "回生"]):
                reply = self.config.get("tongren", {}).get("huisheng")
                logger.info(f"[toml匹配] tongren.huisheng")
                return reply
            elif any(keyword in query for keyword in ["滋补"]):
                reply = self.config.get("tongren", {}).get("zibu")
                logger.info(f"[toml匹配] tongren.zibu")
                return reply
            elif any(keyword in query for keyword in ["鱼", "🐟", "鳔", "yu"]):
                reply = self.config.get("tongren", {}).get("yubiao")
                logger.info(f"[toml匹配] tongren.yubiao")
                return reply
        
        # 龙灯胶囊 longden 分支处理
        elif any(keyword in who for keyword in ["龙灯胶囊", "longden"]):
            if any(keyword in query for keyword in ["盒", "合", "复购", "he"]) and all(
                    keyword not in query for keyword in ["中西医结合", "配合"]):
                reply = self.config.get("longden", {}).get("message")
                logger.info(f"[toml匹配] longden.message")
                return reply
        
        # 机器人群（通用处理）
        elif any(keyword in who for keyword in ["机器人"]):
            if any(keyword in query for keyword in ["妇科", "回生"]):
                reply = self.config.get("tongren", {}).get("huisheng")
                logger.info(f"[toml匹配] 机器人群 -> tongren.huisheng")
                return reply
            elif any(keyword in query for keyword in ["滋补"]):
                reply = self.config.get("tongren", {}).get("zibu")
                logger.info(f"[toml匹配] 机器人群 -> tongren.zibu")
                return reply
            elif any(keyword in query for keyword in ["鱼", "🐟", "鳔", "yu"]):
                reply = self.config.get("tongren", {}).get("yubiao")
                logger.info(f"[toml匹配] 机器人群 -> tongren.yubiao")
                return reply
            elif any(keyword in query for keyword in ["盒", "合", "复购", "he"]) and all(
                    keyword not in query for keyword in ["中西医结合", "配合"]):
                reply = self.config.get("longden", {}).get("message")
                logger.info(f"[toml匹配] 机器人群 -> longden.message")
                return reply
        
        logger.info(f"[toml未匹配] 无对应回复")
        return None
    
    def start_listening(self):
        """启动消息监听
        
        测试要点：
        - T016: AddListenChat是否成功
        - T020: 单对象监听
        - T021: 多对象监听
        """
        logger.info("\n" + "=" * 60)
        logger.info("开始添加监听对象")
        logger.info("=" * 60)
        
        success_count = 0
        fail_count = 0
        
        for contact in self.listen_list:
            try:
                # T016核心测试点：AddListenChat
                logger.info(f"\n正在添加监听: {contact}")
                result = self.wx.AddListenChat(contact, self.message_callback)
                
                if result:
                    success_count += 1
                    logger.info(f"  ✅ 成功添加监听对象: {contact}")
                    logger.info(f"  返回对象: {result}")
                else:
                    fail_count += 1
                    logger.error(f"  ❌ 添加监听失败: {contact}")
                    
            except Exception as e:
                fail_count += 1
                logger.error(f"  ❌ 添加监听对象 {contact} 时发生异常: {str(e)}")
                import traceback
                logger.error(traceback.format_exc())
        
        logger.info("\n" + "=" * 60)
        logger.info(f"监听添加完成：成功 {success_count}/{len(self.listen_list)}, 失败 {fail_count}")
        logger.info("=" * 60)
        
        if success_count == 0:
            logger.error("❌ 没有成功添加任何监听对象，测试失败")
            return False
        
        # T020/T021测试结果
        if len(self.listen_list) == 1:
            logger.info("✅ T020: 单对象监听测试 - 已启动")
        else:
            logger.info(f"✅ T021: 多对象监听测试 - 已启动（{len(self.listen_list)}个对象）")
        
        logger.info("\n" + "🎯" * 30)
        logger.info("监听服务已启动！")
        logger.info("🎯" * 30)
        logger.info("\n📝 测试说明：")
        logger.info("1. 向监听对象发送消息，观察callback是否触发")
        logger.info("2. 发送 '!test' 测试自动回复功能")
        logger.info("3. 发送 '!count' 查看消息统计")
        logger.info("4. 发送 '!stop' 停止监听")
        logger.info("5. 或按 Ctrl+C 停止测试")
        logger.info("\n等待消息中...\n")
        
        # 保持监听运行（T017测试：监听循环）
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n接收到中断信号（Ctrl+C）")
            self.stop()
        
        return True
    
    def stop(self):
        """停止监听服务
        
        测试要点：
        - T016: RemoveListenChat是否成功
        """
        logger.info("\n" + "=" * 60)
        logger.info("正在停止监听服务...")
        logger.info("=" * 60)
        
        self.running = False
        
        # T016核心测试点：RemoveListenChat
        for contact in self.listen_list:
            try:
                logger.info(f"正在移除监听: {contact}")
                result = self.wx.RemoveListenChat(contact)
                if result:
                    logger.info(f"  ✅ 成功移除监听: {contact}")
                else:
                    logger.error(f"  ❌ 移除监听失败: {contact}")
            except Exception as e:
                logger.error(f"  ❌ 移除监听时发生异常: {contact}, {str(e)}")
        
        # 显示统计
        logger.info("\n" + "=" * 60)
        logger.info("监听统计：")
        total = sum(self.message_count.values())
        logger.info(f"  总消息数: {total}")
        for contact, count in self.message_count.items():
            logger.info(f"    - {contact}: {count} 条")
        logger.info("=" * 60)
        
        logger.info("\n✅ 监听服务已停止")
    
    def run(self):
        """运行测试"""
        try:
            self.start_listening()
        except Exception as e:
            logger.error(f"❌ 运行过程中发生未预期的错误: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
        finally:
            logger.info("\n" + "=" * 60)
            logger.info("Phase 4 监听功能测试结束")
            logger.info("=" * 60)


def main():
    """主函数"""
    print("\n" + "🚀" * 30)
    print("Phase 4: 多对象消息监听 - 完整测试")
    print("🚀" * 30)
    
    print("\n📋 测试覆盖：")
    print("  ✅ T016: 监听列表管理（AddListenChat/RemoveListenChat）")
    print("  ✅ T017: 监听循环（消息接收、callback触发）")
    print("  ✅ T018: 窗口健康检查（自动包含在监听机制中）")
    print("  ✅ T019: callback中的自动回复（chat.SendMsg）")
    print("  ✅ T020: 单对象监听（如果listen_list只有1个）")
    print("  ✅ T021: 多对象监听（如果listen_list有多个）")
    
    print("\n⚠️  前置条件：")
    print("  1. 微信4.x已登录")
    print("  2. Windows讲述人已启动（Win+Ctrl+Enter）")
    print("  3. 监听列表中的联系人存在")
    
    print("\n" + "─" * 90)
    
    test = ListenTest()
    test.run()


if __name__ == "__main__":
    main()
