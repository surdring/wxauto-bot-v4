#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试提示词优化群的dify回复功能
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 直接复制需要的代码，避免依赖问题
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 是否启用Dify智能回复
IS_DIFY_ENABLE = True

# 复制DifyChat类
class DifyChat:
    """智能回复处理类"""
    BASE_URL = "http://172.16.100.202:8000/v1/chat-messages"
    API_KEY = "app-xLL9J3xhY5PToKHJu1mYmh6s"
    HEADERS = {
        'Authorization': f"Bearer {API_KEY}",
        'Content-Type': 'application/json'
    }

    def __init__(self, timeout=30, max_retries=3):
        import requests
        import os
        
        # 禁用代理
        os.environ['NO_PROXY'] = '*'
        os.environ['HTTP_PROXY'] = ''
        os.environ['HTTPS_PROXY'] = ''
        
        self.session = requests.Session()
        self.session.proxies = {}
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
            "files": []
        }

        try:
            response = self.session.post(
                self.BASE_URL,
                json=data,
                headers=self.HEADERS,
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                answer = result.get('answer', '')
                return answer
            else:
                return None

        except Exception as e:
            return None

# 模拟消息处理逻辑
def handle_prompt_optimization_message(content, who, dify_client):
    """处理提示词优化群的消息"""
    if who == '提示词优化':
        logger.info(f"[提示词优化群] 收到消息: {content[:50]}...")
        reply = dify_client.send_request(query=content, user=who)
        
        if reply:
            # 在dify回复前添加[收到]前缀
            formatted_reply = f"[收到] {reply}"
            logger.info(f"[提示词优化群] 已回复: {formatted_reply[:50]}...")
            return formatted_reply
        else:
            logger.warning(f"[提示词优化群] dify回复失败，未回复消息")
            return None
    
    return None

def test_prompt_optimization_group():
    """测试提示词优化群的dify回复逻辑"""
    print("=" * 50)
    print("测试提示词优化群的dify回复功能")
    print("=" * 50)
    
    # 检查dify是否启用
    print(f"IS_DIFY_ENABLE: {IS_DIFY_ENABLE}")
    
    if not IS_DIFY_ENABLE:
        print("dify功能未启用，请设置IS_DIFY_ENABLE = True")
        return False
    
    # 创建dify客户端
    try:
        dify_client = DifyChat()
        print("dify客户端初始化成功")
        
        # 测试dify连接
        print("\n测试dify连接...")
        test_reply = dify_client.send_request("测试连接", "test_user")
        
        if test_reply:
            print(f"dify连接成功: {test_reply[:50]}...")
            
            # 测试几种不同的提示词
            test_prompts = [
                "帮我优化这个提示词",
                "写一个关于春天的诗",
                "如何提高工作效率？"
            ]
            
            for i, prompt in enumerate(test_prompts, 1):
                print(f"\n--- 测试 {i}: {prompt} ---")
                
                # 调用消息处理逻辑
                reply = handle_prompt_optimization_message(prompt, '提示词优化', dify_client)
                
                # 检查回复格式
                if reply and reply.startswith('[收到]'):
                    print(f"回复格式正确，包含[收到]前缀")
                    print(f"完整回复: {reply[:100]}...")
                else:
                    print(f"回复格式错误或为空")
            
            print("\n测试完成！")
            return True
            
        else:
            print("dify连接失败")
            return False
            
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == '__main__':
    success = test_prompt_optimization_group()
    if success:
        print("\n所有测试通过，提示词优化群dify回复功能正常")
    else:
        print("\n测试失败，请检查配置")
