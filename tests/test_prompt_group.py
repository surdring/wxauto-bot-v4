#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试提示词优化群的dify回复功能
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 复制DifyChat类
class DifyChat:
    """智能回复处理类"""
    BASE_URL = "http://172.16.100.202:8000/v1/chat-messages"
    API_KEY = "app-xLL9J3xhY5PToKHJu1mYmh6s"
    HEADERS = {
        'Authorization': f"Bearer {API_KEY}",
        'Content-Type': 'application/json'
    }

    def __init__(self, timeout=60, max_retries=3):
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
            logger.info(f"[Dify] 发送请求: {query[:50]}...")
            
            response = self.session.post(
                self.BASE_URL,
                json=data,
                headers=self.HEADERS,
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                answer = result.get('answer', '')
                if answer:
                    logger.info(f"[Dify] 成功获取回复，长度: {len(answer)}")
                    return answer
                else:
                    logger.warning(f"[Dify] 响应中没有answer字段")
                    return None
            else:
                logger.warning(f"[Dify] HTTP错误: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"[Dify] 请求异常: {e}")
            return None

def test_prompt_optimization():
    """测试提示词优化群功能"""
    print("=" * 50)
    print("测试提示词优化群的dify回复功能")
    print("=" * 50)
    
    try:
        dify = DifyChat()
        print("dify客户端初始化成功")
        
        # 测试消息
        test_messages = [
            "帮我优化这个提示词",
            "写一个关于春天的诗",
            "如何提高工作效率？"
        ]
        
        for i, message in enumerate(test_messages, 1):
            print(f"\n--- 测试 {i}: {message} ---")
            
            # 模拟提示词优化群的处理
            reply = dify.send_request(message, "提示词优化")
            
            if reply:
                # 添加[收到]前缀
                formatted_reply = f"[收到] {reply}"
                print(f"原始回复长度: {len(reply)}")
                print(f"格式化回复: {formatted_reply[:100]}...")
                print(f"测试 {i} 成功!")
            else:
                print(f"测试 {i} 失败!")
        
        print("\n测试完成!")
        return True
        
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == '__main__':
    success = test_prompt_optimization()
    print(f"\n结果: {'成功' if success else '失败'}")
