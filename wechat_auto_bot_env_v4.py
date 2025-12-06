"""
clear
cd d:\develop\python\小龙\wxauto-bot-v4
python scripts\clear_cache.py
python wechat_auto_bot_env_v4.py
"""



import os
import sys
import logging
import time
import requests
import threading
from datetime import datetime

# 添加本地 wxauto 路径（兼容性测试）
project_root = os.path.dirname(os.path.abspath(__file__))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)

# 直接导入 wxauto 模块
from wxauto import WeChat, WxParam
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import tomllib

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('wechat_bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 是否启用Dify智能回复
IS_DIFY_ENABLE = False

# 群组常量
GROUP_CUSTOMER = '客户机器人'
GROUP_TEACHER = '老师机器人🤖体验馆'


class WeChatBot:
    def __init__(self):
        # 初始化微信客户端
        try:
            logger.info("正在初始化微信客户端...")
            self.wx = WeChat()
            logger.info(f"微信客户端初始化成功，当前登录：{self.wx.nickname}")
        except Exception as e:
            logger.error(f"微信客户端初始化失败: {str(e)}")
            logger.error("请确保：1. 微信已登录 2. 微信版本匹配")
            raise
        
        self.scheduler = BackgroundScheduler(timezone='Asia/Shanghai')
        self._init_dify_client()
        self.running = True

        try:
            config_path = os.path.join(os.path.dirname(__file__), "config.toml")
            with open(config_path, "rb") as f:
                self.config = tomllib.load(f)

            self._setup_message_sequences(self.config)
            logger.info("成功加载config配置")

        except Exception as e:
            logger.error(f"加载config配置失败: {str(e)}")
            self.enable = False

    def _setup_message_sequences(self, config):
        """从配置文件读取消息序列配置"""
        message_sequences = config.get("message_sequences", {})
        self.message_sequences_7 = message_sequences.get("message_sequences_7", [])
        self.message_sequences_7_14 = message_sequences.get("message_sequences_7_14", [])
        #
        # 奇数日期任务
        self.message_sequences_A7_30 = message_sequences.get("message_sequences_A7_30", [])
        self.message_sequences_A12_30 = message_sequences.get("message_sequences_A12_30", [])
        self.message_sequences_A19_30 = message_sequences.get("message_sequences_A19_30", [])
        
        # 偶数日期任务
        self.message_sequences_B7_30 = message_sequences.get("message_sequences_B7_30", [])
        self.message_sequences_B12_30 = message_sequences.get("message_sequences_B12_30", [])
        self.message_sequences_B19_30 = message_sequences.get("message_sequences_B19_30", [])

    
    def _is_self_message(self, msg_type: str, content: str, sender: str, msg_attr: str) -> bool:
        """判断消息是否为机器人自己发送的
        
        基于config.toml固定模板判断，适用于固定内容回复场景
        
        Args:
            msg_type: 消息类型
            content: 消息内容
            sender: 发送者
            msg_attr: 消息属性
            
        Returns:
            bool: True表示是自己的消息，False表示是他人消息
        """
        # 非文本消息暂不处理
        if msg_type != 'text':
            return False
        
        content_stripped = content.strip()
        
        # 方法1: 检查消息是否匹配config.toml中的回复模板（完全匹配）
        if hasattr(self, 'config') and hasattr(self, 'listen_list'):
            for section in self.listen_list:
                if section in self.config:
                    for msg_key, template_content in self.config[section].items():
                        if isinstance(template_content, str):
                            if content_stripped == template_content.strip():
                                logger.info(f"[跳过自己的消息] 匹配模板 [{section}.{msg_key}]")
                                return True
        
        # 方法2: 兼容微信3.x的sender/attr属性判断
        if sender == 'self' or msg_attr == 'self':
            logger.debug(f"[跳过自己的消息] sender={sender}, attr={msg_attr}")
            return True
        
        return False

    def _init_dify_client(self):
        """初始化智能回复客户端"""
        self.dify = DifyChat()
        
        # 获取自己的昵称
        self.my_nickname = self.wx.nickname

        self.listen_list = [
            'longden',
            'tongren',
            # GROUP_CUSTOMER,
            # GROUP_TEACHER
        ]
        # 消息转发映射：源群 -> 目标群
        self.forward_mapping = {
            GROUP_CUSTOMER: GROUP_TEACHER,
            GROUP_TEACHER: GROUP_CUSTOMER
        }

    def process_message(self, step: dict, room: str) -> bool:
        """处理单条消息发送
        Args:
            step: 消息步骤配置
            room: 聊天室ID
        Returns:
            bool: 是否发送成功
        """
        step_type = step.get('type')
        content = step.get('content')

        if not all([step_type, content]):
            logger.error(f"消息格式错误: {step}")
            return False

        max_retries = 3
        retry_delay = 2

        for retry_count in range(max_retries):
            try:
                if step_type == 'text':
                    result = self.wx.SendMsg(content, room)
                    if result:
                        logger.info(f"✅ 成功发送文本消息到 {room}")
                        time.sleep(2)
                        break  # 成功后退出重试循环
                    else:
                        raise Exception("SendMsg返回False")
                        
                elif step_type == 'image':
                    # 使用项目中的wxauto文件目录
                    image_dir = os.path.join(project_root, 'wxauto文件')
                    file_path = os.path.join(image_dir, content)
                    if not os.path.exists(file_path):
                        logger.error(f"❌ 图片文件不存在: {file_path}")
                        return False
                    
                    result = self.wx.SendFiles(file_path, room)
                    if result:
                        logger.info(f"✅ 成功发送图片 {content} 到 {room}")
                        time.sleep(8)  # 图片发送后等待更长时间
                        break  # 成功后退出重试循环
                    else:
                        raise Exception("SendFiles返回False")
                        
                else:
                    logger.error(f"❌ 不支持的消息类型: {step_type}")
                    return False

            except Exception as e:
                if retry_count < max_retries - 1:
                    logger.debug(f"🔄 消息发送重试 (尝试 {retry_count + 1}/{max_retries}): {str(e)}")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"❌ 消息发送失败，已达到最大重试次数: {room}, {step_type}, {content}\n错误信息: {str(e)}")
                    return False
        
        # for循环正常结束（成功或达到最大重试次数）
        return True

    def process_message_optimized(self, step, room):
        """优化的消息发送（假设已切换到目标窗口）
        
        Args:
            step: 消息步骤配置
            room: 目标聊天室名称
        """
        step_type = step.get('type')
        content = step.get('content')

        if not all([step_type, content]):
            logger.error(f"消息格式错误: {step}")
            return False

        max_retries = 3
        retry_delay = 2

        for retry_count in range(max_retries):
            try:
                if step_type == 'text':
                    # 使用room参数发送（wxauto内部会检测是否需要切换）
                    result = self.wx.SendMsg(content, room)
                    if result:
                        logger.info(f"✅ 成功发送文本消息")
                        time.sleep(0.5)  # 短暂等待确认发送
                        break
                    else:
                        raise Exception("SendMsg返回False")
                        
                elif step_type == 'image':
                    # 使用项目中的wxauto文件目录
                    image_dir = os.path.join(project_root, 'wxauto文件')
                    file_path = os.path.join(image_dir, content)
                    if not os.path.exists(file_path):
                        logger.error(f"❌ 图片文件不存在: {file_path}")
                        return False
                    
                    # 发送文件
                    result = self.wx.SendFiles(file_path, room)
                    if result:
                        logger.info(f"✅ 成功发送图片 {content}")
                        time.sleep(1)  # 图片上传需要时间
                        break
                    else:
                        raise Exception("SendFiles返回False")
                        
                else:
                    logger.error(f"❌ 不支持的消息类型: {step_type}")
                    return False

            except Exception as e:
                if retry_count < max_retries - 1:
                    logger.debug(f"🔄 消息发送重试 (尝试 {retry_count + 1}/{max_retries}): {str(e)}")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"❌ 消息发送失败，已达到最大重试次数: {step_type}, {content}\n错误信息: {str(e)}")
                    return False
        
        return True

    def forward_message_new_api(self, msg, from_group, to_group):
        """转发消息 - 使用 wxauto 内置方法
        
        Args:
            msg: 消息对象
            from_group: 源群名称
            to_group: 目标群名称
        """
        try:
            msg_type = msg.type
            sender = getattr(msg, 'sender', '')
            
            logger.info(f"[消息转发] 类型: {msg_type}, 从 {from_group} 到 {to_group}, 发送者: {sender}")
            
            if msg_type == 'text':
                # 文本消息直接发送
                content = msg.content
                
                # 去掉消息中的@机器人部分
                content_cleaned = content.replace(f'@{self.my_nickname}', '').strip()
                
                try:
                    self.wx.SendMsg(content_cleaned, to_group)
                    logger.info(f"[消息转发] ✅ 文本消息转发成功（已去除@）")
                except Exception as e:
                    logger.error(f"[消息转发] 文本发送失败: {e}")
                
            elif msg_type == 'image':
                # 图片消息：使用 wxauto 内置的 forward() 方法
                try:
                    logger.info(f"[消息转发] 收到图片，等待10秒让大图片完全加载...")
                    time.sleep(3)  # 等待图片完全加载（大图片需要更长时间）
                    
                    logger.info(f"[消息转发] 开始转发图片...")
                    
                    # 直接调用消息对象的 forward() 方法
                    result = msg.forward(to_group, timeout=15)
                    
                    if result and result.get('status') == '成功':
                        logger.info(f"[消息转发] ✅ 图片转发成功")
                    else:
                        logger.warning(f"[消息转发] 图片转发返回: {result}")
                    
                except Exception as e:
                    logger.error(f"[消息转发] 图片转发失败: {str(e)}")
                    import traceback
                    logger.error(traceback.format_exc())
                    
            elif msg_type == 'file':
                # 文件消息：使用内置的 forward() 方法
                try:
                    logger.info(f"[消息转发] 开始转发文件...")
                    
                    # 直接调用消息对象的 forward() 方法
                    result = msg.forward(to_group, timeout=15)
                    
                    if result and result.get('status') == '成功':
                        logger.info(f"[消息转发] ✅ 文件转发成功")
                    else:
                        logger.warning(f"[消息转发] 文件转发返回: {result}")
                    
                except Exception as e:
                    logger.error(f"[消息转发] 文件转发失败: {str(e)}")
                    import traceback
                    logger.error(traceback.format_exc())
            else:
                logger.info(f"[消息转发] 不支持的消息类型: {msg_type}")
                    
        except Exception as e:
            logger.error(f"消息转发失败: {from_group} -> {to_group}, 错误: {str(e)}")

    def _send_sequence_with_log(self, sequences: list, task_name: str):
        """发送消息序列（带日志记录）
        
        Args:
            sequences: 消息序列列表
            task_name: 任务名称（用于日志记录）
        """
        logger.info("=" * 30)
        logger.info(f"⏰ 定时任务触发: {task_name}")
        logger.info(f"⏰ 执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 30)
        
        start_time = time.time()
        try:
            self.send_sequence(sequences)
            elapsed_time = time.time() - start_time
            logger.info("=" * 30)
            logger.info(f"✅ 定时任务完成: {task_name}")
            logger.info(f"⏱️  耗时: {elapsed_time:.2f}秒")
            logger.info("=" * 30)
        except Exception as e:
            elapsed_time = time.time() - start_time
            logger.error("=" * 30)
            logger.error(f"❌ 定时任务失败: {task_name}")
            logger.error(f"❌ 错误信息: {str(e)}")
            logger.error(f"⏱️  耗时: {elapsed_time:.2f}秒")
            logger.error("=" * 30)
            import traceback
            logger.error(traceback.format_exc())
    
    def send_sequence(self, sequences: list):
        """发送指定消息序列"""
        logger.info(f"开始执行消息序列，当前时间：{datetime.now()}")
        for sequence in sequences:
            room = sequence['room']
            logger.info(f"正在处理聊天室: {room}")
            
            # 先切换到目标聊天室（只切换一次）
            try:
                self.wx.ChatWith(room)
                logger.info(f"✅ 已切换到聊天室: {room}")
                time.sleep(2)  # 等待UI加载
            except Exception as e:
                logger.error(f"❌ 切换聊天室失败: {room}, 错误: {str(e)}")
                continue

            # 在同一个聊天窗口中连续发送所有消息
            for i, step in enumerate(sequence['steps']):
                if not self.running:
                    logger.info("检测到停止信号，中断消息序列发送")
                    return
                
                # 发送消息（使用room参数，但因为已经切换过了，不会重复切换）
                success = self.process_message_optimized(step, room)
                
                # 如果不是最后一条消息，添加消息间隔
                if success and i < len(sequence['steps']) - 1:
                    time.sleep(1)  # 消息间隔1秒
                    
        logger.info("当前消息序列发送完成")

    def setup_schedule(self):
        """配置定时任务"""
        logger.info("\n" + "=" * 30)
        logger.info("📋 开始配置定时任务")
        logger.info("=" * 30)
        
        task_count = 0
        
        # 每天7点31发送 message_sequences_7
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=7, minute=31),
            args=[self.message_sequences_7, 'daily_7am'],
            id='daily_7am',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_7am - 每天 07:31")

        # 每天7点30发送 message_sequences_7_14
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=7, minute=30),
            args=[self.message_sequences_7_14, 'daily_7_14'],
            id='daily_7_14',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_7_14 - 每天 07:30")

        # 奇数日期7点30发送 message_sequences_A7_30
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=7, minute=30, day='1,3,5,7,9,11,13,15,17,19,21,23,25,27,29,31'),
            args=[self.message_sequences_A7_30, 'daily_A7_30_odd'],
            id='daily_A7_30_odd',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_A7_30_odd - 奇数日 07:30")

        # 奇数日期12点30发送 message_sequences_A12_30
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=12, minute=30, day='1,3,5,7,9,11,13,15,17,19,21,23,25,27,29,31'),
            args=[self.message_sequences_A12_30, 'daily_A12_30_odd'],
            id='daily_A12_30_odd',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_A12_30_odd - 奇数日 12:30")

        # 奇数日期19点30发送 message_sequences_A19_30
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=19, minute=30, day='1,3,5,7,9,11,13,15,17,19,21,23,25,27,29,31'),
            args=[self.message_sequences_A19_30, 'daily_A19_30_odd'],
            id='daily_A19_30_odd',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_A19_30_odd - 奇数日 19:30")

        # 偶数日期7点30发送 message_sequences_B7_30
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=7, minute=30, day='2,4,6,8,10,12,14,16,18,20,22,24,26,28,30'),
            args=[self.message_sequences_B7_30, 'daily_B7_30_even'],
            id='daily_B7_30_even',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_B7_30_even - 偶数日 07:30")

        # 偶数日期12点30发送 message_sequences_B12_30
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=12, minute=30, day='2,4,6,8,10,12,14,16,18,20,22,24,26,28,30'),
            args=[self.message_sequences_B12_30, 'daily_B12_30_even'],
            id='daily_B12_30_even',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_B12_30_even - 偶数日 12:30")

        # 偶数日期19点30发送 message_sequences_B19_30
        self.scheduler.add_job(
            self._send_sequence_with_log,
            trigger=CronTrigger(hour=19, minute=30, day='2,4,6,8,10,12,14,16,18,20,22,24,26,28,30'),
            args=[self.message_sequences_B19_30, 'daily_B19_30_even'],
            id='daily_B19_30_even',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: daily_B19_30_even - 偶数日 19:30")

        # 添加健康检查任务
        self.scheduler.add_job(
            self._health_check,
            'interval',
            minutes=30,
            id='health_check',
            replace_existing=True
        )
        task_count += 1
        logger.info(f"✅ 任务{task_count}: health_check - 每30分钟")
        
        logger.info("=" * 30)
        logger.info(f"📋 定时任务配置完成，共 {task_count} 个任务")
        logger.info("=" * 30 + "\n")

    def execute_all_scheduled_tasks(self):
        """立即执行所有定时任务（用于测试）"""
        logger.info("=" * 30)
        logger.info("⚡ 立即执行所有定时任务")
        logger.info("=" * 30)
        
        try:
            # 奇数日期任务组
            logger.info("\n📅 【奇数日期任务组】")
            
            # 1. A7_30 (奇数日 7:30)
            if self.message_sequences_A7_30:
                logger.info("📤 执行任务1: message_sequences_A7_30 (奇数日 7:30)")
                self.send_sequence(self.message_sequences_A7_30)
            else:
                logger.info("⏭️  跳过任务1: message_sequences_A7_30 为空")
            
            # 2. A12_30 (奇数日 12:30)
            if self.message_sequences_A12_30:
                logger.info("📤 执行任务2: message_sequences_A12_30 (奇数日 12:30)")
                self.send_sequence(self.message_sequences_A12_30)
            else:
                logger.info("⏭️  跳过任务2: message_sequences_A12_30 为空")
            
            # 3. A19_30 (奇数日 19:30)
            if self.message_sequences_A19_30:
                logger.info("📤 执行任务3: message_sequences_A19_30 (奇数日 19:30)")
                self.send_sequence(self.message_sequences_A19_30)
            else:
                logger.info("⏭️  跳过任务3: message_sequences_A19_30 为空")
            
            # 偶数日期任务组
            logger.info("\n📅 【偶数日期任务组】")
            
            # 4. B7_30 (偶数日 7:30)
            if self.message_sequences_B7_30:
                logger.info("📤 执行任务4: message_sequences_B7_30 (偶数日 7:30)")
                self.send_sequence(self.message_sequences_B7_30)
            else:
                logger.info("⏭️  跳过任务4: message_sequences_B7_30 为空")
            
            # 5. B12_30 (偶数日 12:30)
            if self.message_sequences_B12_30:
                logger.info("📤 执行任务5: message_sequences_B12_30 (偶数日 12:30)")
                self.send_sequence(self.message_sequences_B12_30)
            else:
                logger.info("⏭️  跳过任务5: message_sequences_B12_30 为空")
            
            # 6. B19_30 (偶数日 19:30)
            if self.message_sequences_B19_30:
                logger.info("📤 执行任务6: message_sequences_B19_30 (偶数日 19:30)")
                self.send_sequence(self.message_sequences_B19_30)
            else:
                logger.info("⏭️  跳过任务6: message_sequences_B19_30 为空")
            
            # 7. 执行健康检查
            logger.info("\n🏥 执行任务7: 健康检查")
            self._health_check()
            
            logger.info("=" * 30)
            logger.info("✅ 所有定时任务执行完成")
            logger.info("=" * 30)
            
        except Exception as e:
            logger.error(f"❌ 执行定时任务失败: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
    
    def _health_check(self):
        """健康检查"""
        logger.info("执行健康检查...")
        try:
            # 检查微信连接状态
            sessions = self.wx.GetSession()
            if not sessions:
                logger.warning("微信会话列表为空，可能需要重新初始化")
        except Exception as e:
            logger.error(f"健康检查失败: {str(e)}")

    def message_callback(self, msg, chat):
        """消息回调函数 - 新版API"""
        try:
            who = chat.who
            msg_type = msg.type
            msg_attr = msg.attr
            content = getattr(msg, 'content', '')
            sender = getattr(msg, 'sender', '')
            current_time = datetime.now()
            
            # 🔍 判断是否为自己的消息（微信4.x适配）
            is_self_message = self._is_self_message(msg_type, content, sender, msg_attr)
            
            # 记录收到的消息
            if msg_type == 'text':
                logger.info(f"[收到消息] 来自 {who}, 发送者: {sender}, 类型: 文本, 内容: {content[:50]}...")
            elif msg_type == 'image':
                logger.info(f"[收到消息] 来自 {who}, 发送者: {sender}, 类型: 图片")
            else:
                logger.info(f"[收到消息] 来自 {who}, 发送者: {sender}, 类型: {msg_type}")
            
            # 处理消息转发（不转发自己发送的消息）
            if who in self.forward_mapping and not is_self_message:
                # 判断是否需要转发
                should_forward = False
                
                if who == GROUP_CUSTOMER:
                    # 客户机器人：所有消息都转发
                    should_forward = True
                    # 记录客户群消息转发时间，用于5分钟内老师消息回复判断
                    self.last_customer_forward_time = current_time
                    logger.info(f"[消息转发] 客户群消息已转发，记录时间: {current_time}")
                elif who == GROUP_TEACHER:
                    # 老师机器人：新的转发逻辑
                    # 检查发送者是否为指定人员
                    allowed_senders = ["学恩", "李院长（昀承）", "房涛13271213123"]
                    is_allowed_sender = any(allowed_name in sender for allowed_name in allowed_senders)
                    
                    if not is_allowed_sender:
                        logger.info(f"[消息转发] 发送者 {sender} 不在允许列表中，跳过转发")
                    else:
                        # 1. 有@我们的消息都转发
                        if msg_type == 'text' and f'@{self.my_nickname}' in content:
                            should_forward = True
                            logger.info(f"[消息转发] 检测到@{self.my_nickname}，准备转发")
                        # 2. 检查是否在客户群消息转发后的5分钟内
                        elif hasattr(self, 'last_customer_forward_time'):
                            time_diff = (current_time - self.last_customer_forward_time).total_seconds()
                            if time_diff <= 300:  # 5分钟 = 300秒
                                should_forward = True
                                logger.info(f"[消息转发] 在客户群消息转发后{time_diff:.0f}秒内收到老师消息，准备转发")
                            else:
                                logger.info(f"[消息转发] 距离上次客户群消息转发已超过5分钟({time_diff:.0f}秒)，跳过转发")
                        else:
                            logger.info(f"[消息转发] 未记录到客户群消息转发时间，跳过转发")
                
                if should_forward:
                    target_group = self.forward_mapping[who]
                    self.forward_message_new_api(msg, who, target_group)
            
            # 处理文本消息的其他逻辑（仅对非转发群，且不是自己发送的消息）
            if msg_type == 'text' and who not in self.forward_mapping and not is_self_message:
                # 处理特殊命令
                if content.strip() == "!stop" and sender == "管理员":
                    logger.info("收到停止命令，准备关闭服务...")
                    self.stop()
                    return

                keywords = ["李敏", "张杨", "孙超"]
                if all(keyword not in sender for keyword in keywords):
                    # DIFY智能回复
                    if IS_DIFY_ENABLE:
                        reply = self.dify.send_request(query=content, user=who)
                        logger.info(f"收到dify回复{reply}")
                        # ⚠️ 微信4.x限制：无法获取发送者昵称，不支持@功能
                        chat.SendMsg(reply)
                        logger.info(f"[发送回复] 已回复给 {who}: {reply[:50]}...")
                    # 本地toml配置信息
                    else:
                        reply = self.answer_from_toml(content, who)
                        if reply is not None:
                            # ⚠️ 微信4.x限制：无法获取发送者昵称，不支持@功能
                            chat.SendMsg(reply)
                            logger.info(f"[发送本地toml配置信息] 已回复给 {who}: {reply[:50]}...")
        except Exception as e:
            logger.error(f"消息处理过程中发生错误: {str(e)}")

    def start_listening(self):
        """启动消息监听 - 新版API"""
        logger.info("=" * 30)
        logger.info("开始添加监听对象")
        logger.info(f"监听列表: {self.listen_list}")
        logger.info("=" * 30)
        
        success_count = 0
        fail_count = 0
        
        for contact in self.listen_list:
            try:
                logger.info(f"\n正在添加监听: {contact}")
                # wxauto 新版 API: AddListenChat(name, callback)
                result = self.wx.AddListenChat(contact, self.message_callback)
                
                if result:
                    success_count += 1
                    logger.info(f"  ✅ 成功添加监听对象: {contact}")
                else:
                    fail_count += 1
                    logger.error(f"  ❌ 添加监听失败: {contact}")
                    
            except Exception as e:
                fail_count += 1
                logger.error(f"  ❌ 添加监听对象 {contact} 失败: {str(e)}")
                import traceback
                logger.error(traceback.format_exc())
        
        logger.info("\n" + "=" * 30)
        logger.info(f"监听添加完成：成功 {success_count}/{len(self.listen_list)}, 失败 {fail_count}")
        logger.info("=" * 30)
        
        if success_count == 0:
            logger.error("❌ 没有成功添加任何监听对象")
            return
        
        logger.info("\n🎯 监听服务已启动！等待消息中...\n")

        # 保持监听运行
        while self.running:
            time.sleep(1)

    def stop(self):
        """安全停止服务"""
        logger.info("正在停止服务...")
        self.running = False
        if self.scheduler.running:
            self.scheduler.shutdown()
        logger.info("服务已停止")

    def run(self):
        """启动双线程服务"""
        try:
            logger.info("\n" + "=" * 30)
            logger.info("启动微信机器人服务")
            logger.info("=" * 30)
            
            # 启动定时任务
            logger.info("正在启动定时任务调度器...")
            self.setup_schedule()
            self.scheduler.start()
            logger.info("✅ 定时任务调度器已启动")

            # 启动消息监听（新版API自动在后台线程运行）
            logger.info("\n正在启动消息监听...")
            self.start_listening()

        except (KeyboardInterrupt, SystemExit):
            logger.info("\n接收到退出信号")
            self.stop()
        except Exception as e:
            logger.error(f"\n❌ 运行过程中发生未预期的错误: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            self.stop()
        finally:
            logger.info("\n程序已安全退出")

    def answer_from_toml(self, query, who):
        logger.info(f"query: {query}, who: {who}")
        if "群公告" not in query and "今日分享" not in query:
            # 用户ID分支处理
            if any(keyword in who for keyword in ["同仁堂", "tongren"]):
                if any(keyword in query for keyword in ["妇科", "回生"]):
                    return self.config["tongren"]["huisheng"]
                elif any(keyword in query for keyword in ["滋补"]):
                    return self.config["tongren"]["zibu"]
                elif any(keyword in query for keyword in ["鱼", "🐟", "鳔", "yu"]):
                    return self.config["tongren"]["yubiao"]
            elif any(keyword in who for keyword in ["龙灯胶囊", "longden"]):
                if any(keyword in query for keyword in ["盒", "合", "复购", "he"]) and all(
                        keyword not in query for keyword in ["中西医结合", "配合"]):
                    return self.config["longden"]["message"]
            elif any(keyword in who for keyword in ["机器人"]):
                if any(keyword in query for keyword in ["妇科", "回生"]):
                    return self.config["tongren"]["huisheng"]
                elif any(keyword in query for keyword in ["滋补"]):
                    return self.config["tongren"]["zibu"]
                elif any(keyword in query for keyword in ["鱼", "🐟", "鳔", "yu"]):
                    return self.config["tongren"]["yubiao"]
                elif any(keyword in query for keyword in ["盒", "合", "复购", "he"]) and all(
                        keyword not in query for keyword in ["中西医结合", "配合"]):
                    return self.config["longden"]["message"]
        return None


class DifyChat:
    """智能回复处理类"""
    BASE_URL = "http://172.16.100.202/v1/chat-messages"
    API_KEY = "test"
    HEADERS = {
        'Authorization': f"Bearer {API_KEY}",
        'Content-Type': 'application/json'
    }

    def __init__(self, timeout=10, max_retries=3):
        self.session = requests.Session()
        self.timeout = timeout
        self.max_retries = max_retries
        adapter = requests.adapters.HTTPAdapter(max_retries=max_retries)
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)

    def send_request(self, query: str, user: str) -> str | None:
        data = {
            "inputs": {},
            "query": query,
            "response_mode": "blocking",
            "conversation_id": "",
            "user": user,
            "files": {}
        }

        try:
            response = self.session.post(
                self.BASE_URL,
                json=data,
                headers=self.HEADERS,
                timeout=self.timeout
            )

            if response.status_code == 200:
                answer = response.json().get('answer', '')
                logger.info(f"成功收到 Dify 回复：{answer[:50]}...")
                return answer

        except requests.exceptions.RequestException as e:
            logger.error(f"请求失败: {e}")
            return None


if __name__ == "__main__":
    bot = WeChatBot()
    # logger.info("微信机器人启动中...")
    # bot.run()
    bot.execute_all_scheduled_tasks()
