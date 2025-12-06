import os
import logging
import time
import requests
import threading
from datetime import datetime
from wxauto import WeChat
from wxauto.elements import WxParam
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import tomllib

# import tomli
# from pathlib import Path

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


class WeChatBot:
    def __init__(self):
        self.wx = WeChat()
        self.scheduler = BackgroundScheduler(timezone='Asia/Shanghai')

        self._init_dify_client()
        self.running = True
        self.message_sequences_7 = []
        self.message_sequences_7_14 = []

        try:
            config_path = os.path.join(os.path.dirname(__file__), "config.toml")
            with open(config_path, "rb") as f:
                # self.config = tomllib.load(f)
                self.config = tomllib.load(f)

            self._setup_message_sequences(self.config)
            logger.info("成功加载config配置")

        except Exception as e:
            logger.error(f"加载config配置失败: {str(e)}")
            self.enable = False
        self._setup_message_sequences(self.config)

    def _setup_message_sequences(self, config):
        """从配置文件读取消息序列配置"""
        message_sequences = config.get("message_sequences", {})
        self.message_sequences_7 = message_sequences.get("message_sequences_7", [])
        self.message_sequences_7_14 = message_sequences.get("message_sequences_7_14", [])
        logger.debug(
            f"已加载消息序列配置: {len(self.message_sequences_7)} 个7点序列, {len(self.message_sequences_7_14)} 个7/14点序列")

    def _init_dify_client(self):
        """初始化智能回复客户端"""
        self.dify = DifyChat()
        self.listen_list = [
            '32永安堂复心片晒单群',
            '🐉🏮龙灯胶囊唐山名医群',
            '【北京同仁堂】名医群',
            '机器人'
        ]
        # self.listen_list = [
        #     # 'yongan',
        #     # 'longden',
        #     # 'tongren',
        #     '机器人'
        # ]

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
        retry_delay = 2  # 重试间隔秒数

        for retry_count in range(max_retries):
            try:
                if step_type == 'text':
                    self.wx.SendMsg(content, room)
                    logger.info(f"成功发送文本消息到 {room}")
                    time.sleep(2)
                elif step_type == 'image':
                    file_path = os.path.join(WxParam.DEFALUT_SAVEPATH, content)
                    if not os.path.exists(file_path):
                        logger.error(f"图片文件不存在: {file_path}")
                        return False
                    self.wx.SendFiles(file_path, room)
                    logger.info(f"成功发送图片 {content} 到 {room}")
                    time.sleep(5)
                else:
                    logger.error(f"不支持的消息类型: {step_type}")
                    return False
                return True

            except Exception as e:
                if retry_count < max_retries - 1:
                    logger.warning(f"消息发送失败 (尝试 {retry_count + 1}/{max_retries}): {str(e)}")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"消息发送失败，已达到最大重试次数: {room}, {step_type}, {content}\n错误信息: {str(e)}")
                    return False

        return False

    def send_sequence(self, sequences: list):
        """发送指定消息序列"""
        logger.info(f"开始执行消息序列，当前时间：{datetime.now()}")
        for sequence in sequences:
            room = sequence['room']
            logger.info(f"正在处理聊天室: {room}")

            for step in sequence['steps']:
                if not self.running:
                    logger.info("检测到停止信号，中断消息序列发送")
                    return
                self.process_message(step, room)
        logger.info("当前消息序列发送完成")

    def setup_schedule(self):
        """配置定时任务"""
        # 每天7点发送 message_sequences_7
        self.scheduler.add_job(
            self.send_sequence,
            trigger=CronTrigger(hour=7, minute=1),
            args=[self.message_sequences_7],
            id='daily_7am',
            replace_existing=True
        )

        # 每天7点和14点发送 message_sequences_7_14
        self.scheduler.add_job(
            self.send_sequence,
            trigger=CronTrigger(hour='7,14', minute=0),
            args=[self.message_sequences_7_14],
            id='daily_7am_2pm',
            replace_existing=True
        )

        # 添加健康检查任务
        self.scheduler.add_job(
            self._health_check,
            'interval',
            minutes=30,
            id='health_check',
            replace_existing=True
        )

    def _health_check(self):
        """定期健康检查"""
        logger.info("执行健康检查...")
        try:
            # 检查微信连接状态
            if not self.wx.GetSessionList():
                logger.warning("微信连接可能已断开，尝试重新初始化...")
                self.wx = WeChat()
                # 重新添加监听
                for contact in self.listen_list:
                    self.wx.AddListenChat(who=contact)
        except Exception as e:
            logger.error(f"健康检查失败: {str(e)}")

    def start_listening(self):
        """启动消息监听"""
        for contact in self.listen_list:
            try:
                self.wx.AddListenChat(who=contact)
                logger.info(f"已添加监听对象: {contact}")
            except Exception as e:
                logger.error(f"添加监听对象 {contact} 失败: {str(e)}")

        while self.running:
            try:
                messages = self.wx.GetListenMessage()
                for chat in messages:
                    who = chat.who
                    msg_list = messages.get(chat)
                    for msg in msg_list:
                        if getattr(msg, 'type', '') == 'friend':
                            content = getattr(msg, 'content', '')
                            sender = getattr(msg, 'sender', '')
                            logger.info(f"[收到消息] 来自 {who}, 发送者: {sender}, 内容: {content[:50]}...")

                            # 处理特殊命令
                            if content.strip() == "!stop" and sender == "管理员":
                                logger.info("收到停止命令，准备关闭服务...")
                                self.stop()
                                return

                            keywords = ["李敏", "张杨", "孙超"]
                            if all(keyword not in sender for keyword in keywords):
                                # 智能回复
                                reply = self.dify.send_request(query=content, user=who)
                                logger.info(f"收到dify回复{reply}")
                                if reply is None or reply == '':
                                    reply = self.answer_from_toml(content, who)
                                    if reply is not None:
                                        self.wx.SendMsg(reply, who, at=sender)
                                        logger.info(f"[发送本地toml配置信息] 已回复给 {who}: {reply[:50]}...")
                                else:
                                    self.wx.SendMsg(reply, who, at=sender)
                                    logger.info(f"[发送回复] 已回复给 {who}: {reply[:50]}...")

            except Exception as e:
                logger.error(f"消息监听过程中发生错误: {str(e)}")
                time.sleep(5)  # 出错后等待一段时间再继续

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
            # 启动定时任务
            self.setup_schedule()
            self.scheduler.start()
            logger.info("定时任务调度器已启动")

            # 启动消息监听线程
            listen_thread = threading.Thread(target=self.start_listening)
            listen_thread.daemon = True
            listen_thread.start()
            logger.info("消息监听线程已启动")

            # 保持主线程运行，同时允许优雅退出
            while self.running:
                time.sleep(60)

        except (KeyboardInterrupt, SystemExit):
            logger.info("接收到退出信号")
            self.stop()
        except Exception as e:
            logger.error(f"运行过程中发生未预期的错误: {str(e)}")
            self.stop()
        finally:
            logger.info("程序已安全退出")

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
            else:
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
    # API_KEY = "app-Vsm6BzbI5Rbdk9tdmRtGVzMI"
    API_KEY = "test"
    HEADERS = {
        'Authorization': f"Bearer {API_KEY}",
        'Content-Type': 'application/json'
    }

    def __init__(self, timeout=10, max_retries=3):
        self.session = requests.Session()
        self.timeout = timeout
        self.max_retries = max_retries
        # 添加重试机制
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
            # logger.error(f"请求失败，状态码: {response.status_code}, 响应: {response.text[:100]}...")
            # 其他错误直接返回

        except requests.exceptions.RequestException as e:
            logger.error(f"请求失败: {e}")
            return None


if __name__ == "__main__":
    bot = WeChatBot()
    logger.info("微信机器人启动中...")
    bot.run()
