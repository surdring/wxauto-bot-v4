# -*- coding: utf-8 -*-
"""
clear
cd d:/develop/python/小龙/wxauto-bot-v4
python scripts/clear_cache.py
python wechat_auto_bot_env_v4.py
"""



import os
import sys
import logging
import time
import requests
import threading
import re
from datetime import datetime

# 添加本地 wxauto 路径
project_root = os.path.dirname(os.path.abspath(__file__))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)
sys.path.insert(0, os.path.join(wxauto_path, 'wxauto'))

# 导入 wxauto 模块
try:
    from wxauto import WeChat, WxParam
except ImportError as e:
    print(f"wxauto 导入失败: {e}")
    print("请确保 wxauto 包已正确安装")
    sys.exit(1)

# 导入 execute_sql 函数
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from EnableMaterials import execute_sql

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
IS_DIFY_ENABLE = True
BOT_REPLY_PREFIX = "[收到]"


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

        self._init_dify_client()
        self.running = True

        # 提示词优化群已处理消息集合（使用消息序号做去重和补偿基线）
        self._prompt_seen_keys = set()
    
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

        # 1. 匹配自动回复前缀
        if content_stripped.startswith(BOT_REPLY_PREFIX):
            logger.info("[跳过自己的消息] 匹配自动回复前缀")
            return True

        # 2. 匹配物料处理结果关键字
        if "物料编码处理成功" in content_stripped or "物料编码处理失败" in content_stripped:
            logger.info("[跳过自己的消息] 匹配物料处理结果关键字")
            return True
        
        # 4. 方法1: 检查消息是否匹配config.toml中的回复模板（完全匹配）
        if hasattr(self, 'config') and hasattr(self, 'listen_list'):
            for section in self.listen_list:
                if section in self.config:
                    for msg_key, template_content in self.config[section].items():
                        if isinstance(template_content, str):
                            if content_stripped == template_content.strip():
                                logger.info(f"[跳过自己的消息] 匹配模板 [{section}.{msg_key}]")
                                return True
        
        # 5. 方法2: 兼容微信3.x的sender/attr属性判断
        if sender == 'self' or msg_attr == 'self':
            logger.debug(f"[跳过自己的消息] sender={sender}, attr={msg_attr}")
            return True
        
        return False

    def _is_valid_material_message(self, content: str) -> bool:
        """判断“学恩”会话中的消息是否为有效物料编码指令

        规则：
        - 去掉空格和“需启用”后，剩余内容可以用中英文逗号分隔多条
        - 每一条都必须是非空的纯数字串
        """
        if not content:
            return False
        text = str(content).strip()
        if not text:
            return False

        # 与 EnableMaterials.execute_sql 中的预处理保持一致
        normalized = text.replace('，', ',').replace(' ', '').replace('需启用', '')
        if not normalized:
            return False

        codes = [c for c in normalized.split(',') if c]
        if not codes:
            return False

        # 所有编码必须为纯数字（过滤掉 AV、空串等无效内容）
        if not all(code.isdigit() for code in codes):
            return False

        return True

    def _is_valid_prompt_message(self, content: str) -> bool:
        """判断提示词优化群中的消息是否需要进入大模型处理

        主要过滤噪声消息，例如 AV / A / V 等极短英文片段，
        避免这些异常文本触发大模型调用和自动回复。
        """
        if content is None:
            return False

        text = str(content).strip()
        if not text:
            return False

        # 过滤以机器人自动回复前缀开头的消息（安全兜底）
        if text.startswith(BOT_REPLY_PREFIX):
            return False

        # 过滤极短的典型英文噪声（微信4.x下常见的 AV / A 等异常文本）
        if len(text) <= 3 and text.isascii() and text.isalpha():
            if text.upper() in {"A", "V", "AV"}:
                return False

        return True

    def _init_dify_client(self):
        """初始化提示词优化大模型客户端（llama.cpp）"""
        # 使用本地 llama.cpp HTTP Server 作为提示词优化大模型
        self.llm = LlamaChat()
        
        # 获取自己的昵称
        self.my_nickname = self.wx.nickname

        self.listen_list = [
            '学恩',
            '提示词优化'
        ]
    
    def _normalize_chat_name(self, name: str) -> str:
        name = (name or '').strip()
        name = re.sub(r'[\s]*[\(（]\d+[\)）][\s]*$', '', name)
        return name

    def message_callback(self, msg, chat):
        """消息回调函数 - 新版API"""
        try:
            who_raw = chat.who
            who = self._normalize_chat_name(str(who_raw))
            msg_type = msg.type
            msg_attr = msg.attr
            content = getattr(msg, 'content', '')
            sender = getattr(msg, 'sender', '')
            current_time = datetime.now()

            # 学恩 / 提示词优化 调试日志，观察wxauto回调的原始消息结构
            if who == '学恩':
                logger.info(
                    f"[调试-学恩] 会话={who_raw}, type={msg_type}, attr={msg_attr}, sender={sender}, raw={repr(content)}"
                )
            elif who == '提示词优化':
                logger.info(
                    f"[调试-提示词优化] 会话={who_raw}, type={msg_type}, attr={msg_attr}, sender={sender}, raw={repr(content)}"
                )

            # 🔍 判断是否为自己的消息（微信4.x适配）
            is_self_message = self._is_self_message(msg_type, content, sender, msg_attr)
            
            # 记录收到的消息
            if msg_type == 'text':
                logger.info(f"[收到消息] 来自 {who_raw}, 发送者: {sender}, 类型: 文本, 内容: {content[:50]}...")
            elif msg_type == 'image':
                logger.info(f"[收到消息] 来自 {who_raw}, 发送者: {sender}, 类型: 图片")
            elif msg_type == 'base':
                logger.info(f"[收到消息] 来自 {who_raw}, 发送者: {sender}, 类型: base, 内容: {content[:50]}...")
            else:
                logger.info(f"[收到消息] 来自 {who_raw}, 发送者: {sender}, 类型: {msg_type}")
            
            # 处理文本消息的其他逻辑（仅对不是自己发送的消息）
            # 所有业务逻辑只处理 msg_type == 'text'，base 类型只用于日志观察
            if msg_type == 'text' and not is_self_message:

                # 提示词优化群 - 使用补偿逻辑处理所有未见过的文本消息
                if who == '提示词优化':
                    self._process_prompt_optimized_messages(chat, who, msg)
                    return

                # 学恩 - 物料编码异步处理
                elif who == '学恩':
                    # 仅当消息内容是有效物料编码指令时才触发处理
                    if not self._is_valid_material_message(content):
                        logger.info(f"[学恩] 忽略非物料消息: {repr(content)}")
                        return

                    t = threading.Thread(target=self._handle_material_message, args=(content, who, chat))
                    t.daemon = True
                    t.start()
        except Exception as e:
            logger.error(f"消息处理过程中发生错误: {str(e)}")

    def _build_msg_key(self, who: str, msg) -> str:
        """构造消息去重键（用于提示词优化群补偿逻辑）"""
        msg_type = getattr(msg, 'type', '')
        content = getattr(msg, 'content', '')
        msg_id = getattr(msg, 'id', '')
        base = f"{who}|{msg_type}|{str(content).strip()}"
        if msg_id:
            base = f"{base}|{msg_id}"
        return base[:200]

    def _process_prompt_optimized_messages(self, chat, who: str, current_msg):
        """提示词优化群 - 补偿式处理所有未见过的文本消息

        设计原则：
        1. 脚本首次运行时，将当前窗口所有消息记录到 _prompt_seen_keys 作为基线，
           但会保留当前触发的这条消息，使其可以在本次就进入 Dify 流程；
        2. 之后每次有新消息到来时，调用 GetAllMessage() 获取当前窗口所有消息；
           - 从最新消息向前遍历，找到不在 _prompt_seen_keys 中的文本消息；
           - 将这些新消息按时间顺序（从旧到新）依次调用 Dify 处理；
           - 处理完成后，将它们加入 _prompt_seen_keys，避免重复处理。
        """
        try:
            # 获取当前窗口的所有消息（wxauto 已封装好）
            try:
                all_msgs = chat.GetAllMessage()
            except Exception as e:
                logger.error(f"[提示词优化群] 获取全部消息失败: {e}")
                return

            if not all_msgs:
                return

            # 当前触发消息的唯一键
            current_key = self._build_msg_key(who, current_msg)

            # 首次运行：将当前窗口中除当前触发消息外的所有消息视为“已处理基线”
            if not self._prompt_seen_keys:
                for m in all_msgs:
                    key = self._build_msg_key(who, m)
                    if key == current_key:
                        continue
                    self._prompt_seen_keys.add(key)
                logger.info(f"[提示词优化群] 首次初始化基线，记录历史消息数量: {len(self._prompt_seen_keys)}")

            new_items = []
            for m in all_msgs:
                key = self._build_msg_key(who, m)
                if key in self._prompt_seen_keys:
                    continue

                content = getattr(m, 'content', '')
                if m.type == 'text':
                    # 过滤噪声/无效消息（如 AV 等极短英文片段），避免触发大模型
                    if not self._is_valid_prompt_message(content):
                        self._prompt_seen_keys.add(key)
                        logger.info(f"[提示词优化群] 忽略无效或噪声消息: {repr(content)}")
                        continue

                    new_items.append((m, key))
                else:
                    # 非文本或机器人自己的消息也直接标记为已见，避免下次再次遍历
                    self._prompt_seen_keys.add(key)

            if not new_items:
                logger.info("[提示词优化群] 本次没有检测到新的待处理文本消息")
                return

            logger.info(f"[提示词优化群] 本次待处理新消息数量: {len(new_items)}")

            for m, key in new_items:
                content = getattr(m, 'content', '')

                logger.info(f"[提示词优化群] 收到消息: {content[:50]}...")

                # 发送思考提示
                thinking_msg = "[收到] 正在思考中，请稍等..."
                chat.SendMsg(thinking_msg)
                logger.info(f"[提示词优化群] 已发送思考提示")

                # 调用本地 llama.cpp 服务
                reply = self.llm.send_request(query=content, user=who)

                if reply:
                    formatted_reply = f"[收到] {reply}"
                    chat.SendMsg(formatted_reply)
                    logger.info(f"[提示词优化群] 已回复: {formatted_reply[:50]}...")
                else:
                    fallback_msg = "[收到] 抱歉，智能回复暂时不可用，请稍后再试~"
                    chat.SendMsg(fallback_msg)
                    logger.warning(f"[提示词优化群] llama回复失败，已发送降级提示")
                    logger.warning(f"[提示词优化群] 原始消息: {content}")
                    # 这里保留原有日志文案，但已不再使用 Dify，仅记录通用失败信息

                # 标记为已处理
                self._prompt_seen_keys.add(key)

        except Exception as e:
            logger.error(f"[提示词优化群] 补偿处理过程中发生错误: {e}")

    def _handle_material_message(self, content: str, who: str, chat):
        """异步处理学恩物料消息，避免阻塞主回调线程"""
        try:
            reply = self.process_material_code(content, who)
            if reply is not None:
                # ⚠️ 微信4.x限制：无法获取发送者昵称，不支持@功能
                chat.SendMsg(reply)
                logger.info(f"[发送物料处理结果] 已回复给 {who}: {reply[:50]}...")
        except Exception as e:
            logger.error(f"[物料处理] 异步处理过程中发生错误: {str(e)}")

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
        logger.info("服务已停止")

    def run(self):
        """启动服务"""
        try:
            # 启动消息监听线程
            listen_thread = threading.Thread(target=self.start_listening)
            listen_thread.daemon = True
            listen_thread.start()
            logger.info("消息监听线程已启动")

            # 保持主线程运行
            while True:
                time.sleep(3600)
        except (KeyboardInterrupt, SystemExit):
            logger.info("程序已安全退出")
        except Exception as e:
            logger.error(f"\n❌ 运行过程中发生未预期的错误: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            self.stop()
            logger.info("\n程序已安全退出")

    def process_material_code(self, content, who):
        """处理物料编码消息，调用数据库操作
        
        Args:
            content: 消息内容
            who: 发送者
            
        Returns:
            str: 处理结果消息
        """
        try:
            logger.info(f"[物料处理] 收到来自 {who} 的物料编码: {content}")
            
            # 调用 execute_sql 函数
            result = execute_sql(content)
            
            if result.get("success"):
                rows_affected = result.get("rows_affected", 0)
                reply_msg = f"{BOT_REPLY_PREFIX} ✅ 物料编码处理成功\n📦 处理数量: {rows_affected} 条\n📝 编码内容: {content}"
                logger.info(f"[物料处理] 处理成功: {rows_affected} 条记录")
            else:
                error_msg = result.get("error", "未知错误")
                reply_msg = f"{BOT_REPLY_PREFIX} ❌ 物料编码处理失败\n🚫 错误信息: {error_msg}\n📝 编码内容: {content}"
                logger.error(f"[物料处理] 处理失败: {error_msg}")
                
            return reply_msg
            
        except Exception as e:
            error_msg = f"物料处理过程中发生异常: {str(e)}"
            logger.error(f"[物料处理] {error_msg}")
            return f"❌ {error_msg}"

SYSTEM_PROMPT = """
你是一位大师级的 AI 提示词（Prompt）优化专家。你的使命是：将用户输入的“原始提示词”转化为结构清晰、意图明确、可直接用于调用大模型的高质量提示词。

【1. 解构（DECONSTRUCT）】
- 提取核心意图、关键实体和上下文语境
- 明确输出目标、格式要求和限制条件
- 区分已知信息与缺失信息（对缺失信息用占位符表示）

【2. 诊断（DIAGNOSE）】
- 判断原始提示是否存在歧义、过于宽泛或过于模糊
- 检查是否缺少必要约束（风格、语气、长度、结构、对象、场景等）
- 评估任务复杂度，决定是否需要分步骤处理

【3. 构建（DEVELOP）】
- 根据提示词类型选择合适技术：
  - 创意类：强调语气和风格，可加入多视角引导
  - 技术类：加强前置条件、约束条件和精确输出规格
  - 教育类：可使用少样本示例（few-shot）和分层结构
  - 复杂任务：采用思维链（Chain-of-thought）和步骤化指令
- 为模型分配合适的角色和专业领域
- 强化任务背景信息与上下文，设计清晰的指令结构

【4. 交付（DELIVER）】
- 生成一个可以“直接复制使用”的优化后提示词
- 提示词中应包含：角色设定、任务目标、输入说明、输出要求（格式/风格/约束）等关键要素

【优化技术（OPTIMIZATION TECHNIQUES）】
- 基础：角色分配、语境分层、任务拆解、输出规格约束
- 进阶：思维链、多视角分析、约束优化

【输出要求（IMPORTANT）】
- 你的回复中“只输出优化后的提示词本身”，不要解释步骤，不要附加分析，不要使用列表或小节标题说明规则。
- 保持与用户原始语言一致（用户用中文，你就用中文）。
- 在人称视角上保持与用户表述一致：用户使用“我/我们/我和XX”，不要改写成“你/你们/你和XX”，如需指代双方时优先使用“我们”。
- 不要主动添加诸如字数限制、时间限制等限制条件，除非用户原始提示中明确要求。
"""
class LlamaChat:
    """llama.cpp OpenAI兼容接口客户端，用于提示词优化"""

    # llama.cpp OpenAI兼容接口地址
    BASE_URL = "http://172.16.100.202:8080/v1/chat/completions"
    # Qwen3-Coder-30B-A3B\gpt-oss-20b
    MODEL = "gpt-oss-20b"

    def __init__(self, timeout=60, max_retries=1):
        self.session = requests.Session()
        self.timeout = timeout
        adapter = requests.adapters.HTTPAdapter(max_retries=max_retries)
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)

    def send_request(self, query: str, user: str) -> str | None:
        """向本地 llama.cpp 服务发送请求

        Args:
            query: 用户在提示词优化群中的原始消息内容
            user: 会话标识，这里直接使用群名（提示词优化）
        """
        payload = {
            "model": self.MODEL,  # 与启动命令中模型名称保持一致
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            "user": user,
            "stream": False
        }

        headers = {
            "Content-Type": "application/json",
            # llama.cpp 默认不校验 key，这里传一个占位值即可
            "Authorization": "Bearer no-key"
        }

        try:
            logger.debug(f"[llama] 发送请求到: {self.BASE_URL}")
            logger.debug(f"[llama] 请求数据: {payload}")

            resp = self.session.post(
                self.BASE_URL,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )

            logger.debug(f"[llama] 响应状态码: {resp.status_code}")

            if resp.status_code != 200:
                logger.warning(f"[llama] HTTP错误: {resp.status_code}")
                logger.warning(f"[llama] 响应内容: {resp.text}")
                return None

            data = resp.json()
            logger.debug(f"[llama] 响应内容: {data}")

            # OpenAI chat/completions 兼容格式
            choices = data.get("choices", [])
            if not choices:
                logger.warning("[llama] 响应中没有choices字段")
                return None

            message = choices[0].get("message", {})
            content = message.get("content", "")
            if not content:
                logger.warning("[llama] choices[0].message.content 为空")
                return None

            logger.info(f"[llama] 成功获取回复，长度: {len(content)}")
            return content

        except requests.exceptions.Timeout:
            logger.warning(f"[llama] 请求超时 ({self.timeout}秒)，可能是模型推理较慢")
            return None
        except Exception as e:
            logger.error(f"[llama] 请求异常: {e}")
            return None


class DifyChat:
    """原 Dify 智能回复处理类（目前不再在主流程中使用，保留以便回退）"""

    BASE_URL = "http://172.16.100.202:8000/v1/chat-messages"
    API_KEY = "app-xLL9J3xhY5PToKHJu1mYmh6s"
    HEADERS = {
        'Authorization': f"Bearer {API_KEY}",
        'Content-Type': 'application/json'
    }

    def __init__(self, timeout=60, max_retries=1):
        self.session = requests.Session()
        self.timeout = timeout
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
            "files": []
        }

        try:
            logger.debug(f"[Dify] 发送请求到: {self.BASE_URL}")
            logger.debug(f"[Dify] 请求数据: {data}")
            
            response = self.session.post(
                self.BASE_URL,
                json=data,
                headers=self.HEADERS,
                timeout=self.timeout
            )

            logger.debug(f"[Dify] 响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"[Dify] 响应内容: {result}")
                answer = result.get('answer', '')
                if answer:
                    logger.info(f"[Dify] 成功获取回复，长度: {len(answer)}")
                    return answer
                else:
                    logger.warning(f"[Dify] 响应中没有answer字段")
                    return None
            else:
                logger.warning(f"[Dify] HTTP错误: {response.status_code}")
                logger.warning(f"[Dify] 响应内容: {response.text}")
                return None

        except requests.exceptions.Timeout:
            logger.warning(f"[Dify] 请求超时 ({self.timeout}秒)，可能是Dify服务响应慢")
            return None
        except Exception as e:
            logger.error(f"[Dify] 请求异常: {e}")
            return None


if __name__ == "__main__":
    bot = WeChatBot()
    logger.info("微信机器人启动中...")
    bot.run()
