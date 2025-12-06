#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速检查dify连接状态
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

# 配置日志
logging.basicConfig(level=logging.DEBUG)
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

        except Exception as e:
            logger.error(f"[Dify] 请求异常: {e}")
            return None

def quick_test():
    print("=" * 50)
    print("快速检查dify连接状态")
    print("=" * 50)
    
    try:
        dify = DifyChat()
        print("dify客户端初始化成功")
        
        # 测试连接
        print("\n测试dify连接...")
        result = dify.send_request("你好", "test_user")
        
        if result:
            print(f"连接成功! 回复: {result[:100]}...")
            return True
        else:
            print("连接失败!")
            return False
            
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == '__main__':
    success = quick_test()
    print(f"\n结果: {'成功' if success else '失败'}")
