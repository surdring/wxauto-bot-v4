#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Dify真实回复功能测试
直接连接dify服务器，测试真实的消息返回
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 直接复制DifyChat类定义
class DifyChat:
    """智能回复处理类"""
    BASE_URL = "http://172.16.100.202/v1"
    API_KEY = "app-xLL9J3xhY5PToKHJu1mYmh6s"
    HEADERS = {
        'Authorization': f"Bearer {API_KEY}",
        'Content-Type': 'application/json'
    }

    def __init__(self, timeout=10, max_retries=3):
        import requests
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
                return answer

        except Exception as e:
            print(f"请求失败: {e}")
            return None


def test_real_dify():
    """测试真实dify回复"""
    print("=" * 50)
    print("Dify真实回复测试")
    print("=" * 50)
    
    dify = DifyChat()
    
    # 测试日常对话
    print("\n1. 测试日常问候:")
    result1 = dify.send_request("你好", "test_user")
    print(f"   输入: 你好")
    print(f"   输出: {result1}")
    
    # 测试天气问题
    print("\n2. 测试天气询问:")
    result2 = dify.send_request("今天天气怎么样？", "test_user")
    print(f"   输入: 今天天气怎么样？")
    print(f"   输出: {result2}")
    
    # 测试工作建议
    print("\n3. 测试工作建议:")
    result3 = dify.send_request("能给我一些工作建议吗？", "test_user")
    print(f"   输入: 能给我一些工作建议吗？")
    print(f"   输出: {result3}")
    
    # 测试复杂问题
    print("\n4. 测试复杂问题:")
    result4 = dify.send_request("请解释一下人工智能的发展历史", "test_user")
    print(f"   输入: 请解释一下人工智能的发展历史")
    print(f"   输出: {result4}")
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)


if __name__ == '__main__':
    test_real_dify()
