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
        self._setup_message_sequences()
        self._init_dify_client()
        self.running = True

    def _setup_message_sequences(self):
        """消息序列配置"""
        self.message_sequences_7 = [
            # 同仁堂消息序列
            {
                'room': '【北京同仁堂】名医群',
                'steps': [
                    ('text',
                     """北京同仁堂独家【鱼🐟鳔丸】[玫瑰]\n培元固本，延年益寿[强]\n治疗各种中老年衰弱症和不孕不育症[强]\n汇聚八大名方 ,补五脏和六腑·肝脾肾同调·和中补气·安神生血。\n阴阳双补,男女通用,安全有效 ,起效迅速!\n❶阳痿不举或早泄遗精的\n❷备孕期间男士精子成活率低的\n❸女士卵泡成熟度差的，习惯性流产的\n❹更年期提前的\n❺骨蒸潮热的\n❻睡眠质量不好的，\n❼病后体虚的\n❽想延年益寿的，\n❾感觉自己精力不够充沛的\n❿浑身哪儿哪儿都不舒服的\n以上症状都可以找鱼鳔丸帮忙，小药丸大能量🤗🤗🤗"""),
                    ('image', 'yu1.jpg'),
                    ('image', 'yu2.jpg'),
                    ('text',
                     """北京同仁堂独家【滋补健身丸】[玫瑰]\n理脾胃•祛痰湿•减肥胖\n补肾气•消胀气•除倦怠\n血糖高 血脂高 血压高 尿酸高 胆固醇高\n五高人群和身体长期亚健康人群\n调理身体首选【滋补健身丸】[强]"""),
                    ('image', 'zb.jpg'),
                    ('text',
                     """北京同仁堂独家【妇科回生丸】[玫瑰]\n1⃣补气:解气血亏虚\n2⃣生血:健脾胃,保后续气血化生有源\n3⃣活血散瘀:保证气血运行\n4⃣疏肝行气:防气滞血瘀\n5⃣收敛固涩:防气血流失\n---集补气、生血、活血、化瘀、防漏于一体,\"活血不伤血、养血不留瘀\"全面调理气血[强]\n\n【妇科回生丸】临床应用[玫瑰]\n卵巢囊肿、子宫肌瘤、子宫内膜异位症、盆腔炎、腺肌症、输卵管积液、子宫内膜增生、附件炎、子宫内膜炎、乳腺增生、乳腺炎、血瘀型痛经、产后恶露不尽、内分泌失调、多囊卵巢综合症、附件炎、盆腔炎属气虚、血瘀者、不明原因的不孕症、月经不调、闭经等"""),
                    ('image', 'fu1.jpg'),
                    ('image', 'fu2.jpg'),
                    ('image', 'fu3.jpg')
                ]
            },
            # 永安堂消息序列
            {
                'room': '32永安堂复心片晒单群',
                'steps': [
                    ('text',
                     """北京同仁堂•鱼🐟鳔丸\n❶零售价116元，\n❷晒单+分享红包🧧一盒10元，赠品不发红包。\n❸消费者政策:5盒送1盒\n❹助孕一盒2.5天，\n    其他都是按一盒5天"""),
                    ('text', """北京同仁堂独家【鱼🐟鳔丸】\n培元固本，延年益寿[强]\n治疗各种中老年衰弱症和不孕不育症[强]\n汇聚八大名方 ,补五脏和六腑·肝脾肾同调·中和补气·安神生血。\n阴阳双补,男女通用,安全有效 ,起效迅速!\n❶阳痿不举或早泄遗精的\n❷备孕期间男士精子成活率低的\n❸女士卵泡成熟度差的，习惯性流产的\n❹更年期提前的\n❺骨蒸潮热的\n❻睡眠质量不好的，\n❼病后体虚的\n❽想延年益寿的，\n❾感觉自己精力不够充沛的\n❿浑身哪儿哪儿都不舒服的\n以上症状都可以找鱼鳔丸帮忙，小药丸大能量🤗🤗🤗
                            """),
                    ('image', 'yu1.jpg'),
                    ('image', 'yu2.jpg'),
                    ('text',
                     """修正•复心片\n零售价39.8元，一盒服用4天\n脑梗心梗恢复期一盒服用2天\n\n❶>连锁工资每盒3元\n❷>群内红包🧧:\n每天第一个晒单+分享5元，\n每天累计晒单分享盒数最多5元\n❸>消费者政策:\n5盒送1盒、10盒送2盒"""),
                    ('text',
                     """修正•复心片适用病症和人群:[玫瑰]\n【抗凝血、活血化瘀、降血脂、理气通脉、软化血管】\n1、心脏支架、心脏搭桥人群，呵护心脏更舒服!\n2、糖尿病人群，防治和延缓并发病!\n3、得过脑梗、心梗人群，抗凝，溶栓预防复发!\n4、血脂异常人群(甘油三酯、胆固醇、低密度脂蛋白)，\n降血脂快!还能软化血管!\n预防
                     治疗动脉硬化!\n防治因动脉硬化引起的高血压和冠心病!\n5、冠心病、心绞痛、心悸、胸闷气短、心律失常（早搏，房颤，心率过速）\n软化血管，活血化瘀，理气通脉，解决症状见效快!"""),
                    ('image', 'fxp1.jpg'),
                    ('image', 'fxp2.jpg')
                ]
            }
        ]
        self.message_sequences_7_14 = [
            # 龙灯胶囊消息序列（保持原有结构）
            {
                "room": "🐉🏮龙灯胶囊唐山名医群",
                "steps": [
                    ("text",
                     "龙灯胶囊服用方法🌻\n\n①一般病症\n一天两次，一次一粒，\n一盒服用30天\n\n②脑梗急性期治疗和脑梗后遗症\n轻症:一天两次，一次两粒\n一盒服用15天\n重症:一天三次，一次两粒\n一盒服用10天\n注意⚠️为了避免个别患者出现瞑眩反应的头晕头疼，\n前5天按一天两次，一次一粒\n5天后按正常剂量服用。"),
                    ("text",
                     "龙灯胶囊:鲜赤龙+灯盏细辛\n❶鲜赤龙活体入药+最先进的低温萃取技术+粒子膜包裹工艺\n=全酶类成分提取+8种氨基酸+吸收利用率高不刺激胃\n鲜赤龙酶活高于干地龙40倍⚠️\n【蚓激酶‌】：抗凝溶栓\n延长血小板血栓和纤维蛋白血栓的形成时间，从而降低血液的粘稠度，达到溶解血栓目的。\n【纤溶酶‌】：促进纤维蛋白的降解，溶解血栓‌本体（纤维蛋白）。\n【蚓纤溶酶‌】：具有良好的溶栓效果，能够直接溶解纤维蛋白及激活纤溶酶原‌。\n【胶原酶‌】：分解胶原蛋白，切断纤维蛋白肽链。参与组织修复和再生过程‌。\n【超氧化物歧化酶】:抗氧化和抗衰老，抗动脉硬化。\n【氨基酸】:促进神经元修复，营养中枢神经。\n❷灯盏细辛全成分提取！\n野黄芩苷含量高于国家标准6倍⚠️\n灯盏花素透过血脑屏障！打通微循环，建立侧支微循环。保护神经元，促进神经细胞修复，修护脑神经。"),
                    ("image", "ld.jpg")
                ]
            }
        ]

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
        #     'yongan',
        #     'longden',
        #     'tongren',
        #     '机器人'
        # ]

    def process_message(self, step: tuple, room: str):
        """处理单条消息发送"""
        step_type, content = step
        max_retries = 3
        retry_count = 0

        while retry_count < max_retries:
            try:
                if step_type == 'text':
                    self.wx.SendMsg(content, room)
                    logger.info(f"已发送文本消息到 {room}")
                    time.sleep(2)
                elif step_type == 'image':
                    file_path = os.path.join(WxParam.DEFALUT_SAVEPATH, content)
                    if not os.path.exists(file_path):
                        logger.error(f"图片文件不存在: {file_path}")
                        return
                    self.wx.SendFiles(file_path, room)
                    logger.info(f"已发送图片 {content} 到 {room}")
                    time.sleep(5)
                break  # 成功发送，跳出循环
            except Exception as e:
                retry_count += 1
                logger.error(f"消息发送失败 (尝试 {retry_count}/{max_retries}): {str(e)}")
                time.sleep(2)  # 短暂延迟后重试

        if retry_count == max_retries:
            logger.error(f"消息发送失败，已达到最大重试次数: {room}, {step_type}, {content}")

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

                            keywords = ["李敏", "张扬"]
                            if all(keyword not in sender for keyword in keywords):
                                # 智能回复
                                reply = self.dify.send_request(query=content, user=who)
                                if reply:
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


class DifyChat:
    """智能回复处理类"""
    # BASE_URL = "http://47.96.159.100:8084/v1/chat-messages"
    BASE_URL = "http://172.16.100.202/v1/chat-messages"
    API_KEY = "app-Vsm6BzbI5Rbdk9tdmRtGVzMI"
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

        for attempt in range(self.max_retries):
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

                logger.error(f"请求失败，状态码: {response.status_code}, 响应: {response.text[:100]}...")

                # 如果是服务器错误，尝试重试
                if 500 <= response.status_code < 600:
                    logger.warning(f"服务器错误，尝试重试 ({attempt + 1}/{self.max_retries})")
                    time.sleep(2)  # 短暂延迟后重试
                    continue

                # 其他错误直接返回
                break

            except requests.exceptions.Timeout:
                logger.error(f"请求超时，尝试重试 ({attempt + 1}/{self.max_retries})")
                time.sleep(2)

            except requests.exceptions.RequestException as e:
                logger.error(f"请求失败: {e}")
                break

        # 所有重试都失败，返回默认回复
        return None


if __name__ == "__main__":
    bot = WeChatBot()
    logger.info("微信机器人启动中...")
    bot.run()
