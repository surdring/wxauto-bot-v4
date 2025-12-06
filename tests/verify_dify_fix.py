#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证dify URL修复
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 复制DifyChat类（使用修复后的URL）
class DifyChat:
    """智能回复处理类"""
    BASE_URL = "http://172.16.100.202:8000/v1/chat-messages"  # 修复后的URL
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
            logger.info(f"[Dify] 发送请求到: {self.BASE_URL}")
            logger.info(f"[Dify] 查询内容: {query[:50]}...")
            
            response = self.session.post(
                self.BASE_URL,
                json=data,
                headers=self.HEADERS,
                timeout=self.timeout
            )

            logger.info(f"[Dify] 响应状态码: {response.status_code}")
            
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
                logger.warning(f"[Dify] 响应内容: {response.text[:200]}...")
                return None

        except Exception as e:
            logger.error(f"[Dify] 请求异常: {e}")
            return None

def verify_fix():
    """验证URL修复"""
    print("=" * 50)
    print("验证dify URL修复")
    print("=" * 50)
    
    try:
        dify = DifyChat()
        print(f"dify URL: {dify.BASE_URL}")
        
        # 测试修复后的URL
        print("\n测试修复后的URL...")
        result = dify.send_request("写一个关于春天的诗", "提示词优化")
        
        if result:
            print(f"修复成功! 回复长度: {len(result)}")
            print(f"回复预览: {result[:100]}...")
            
            # 测试格式化
            formatted = f"[收到] {result}"
            print(f"格式化回复: {formatted[:100]}...")
            return True
        else:
            print("修复失败!")
            return False
            
    except Exception as e:
        print(f"验证失败: {e}")
        return False

if __name__ == '__main__':
    success = verify_fix()
    print(f"\n结果: {'成功' if success else '失败'}")
