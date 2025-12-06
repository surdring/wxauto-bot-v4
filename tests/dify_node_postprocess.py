#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""dify 代码执行节点本地测试版本

功能：
- 接收完整的 Dify 回复文本（包含 <think>...</think> 思维内容和英文解释）
- 删除所有 <think>...</think> 段落
- 只保留其中的中文内容和常用中文标点，丢弃英文说明
- 返回字典：{"result": 处理后的文本}

在 Dify 的代码执行节点中，可以直接复制 main(text: str) 函数使用。
"""

import re
from typing import Dict, Any


def main(text: str) -> Dict[str, Any]:
    """dify 代码执行节点入口

    参数：
        text: Dify 的原始回复文本（字符串）

    返回：
        {"result": 处理后的文本}
    """
    # 防御性处理，保证是字符串
    if not isinstance(text, str):
        text = str(text)

    # 1. 删除所有 <think>...</think> 段落（如果没有 think 标签，这一步什么都不会改）
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)

    # 2. 统一换行符
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")

    # 3. 按行处理：只保留“包含中文”的部分，并且只抽取这一行中的中文字符+常用中文标点
    lines = []
    for line in cleaned.split("\n"):
        # 提取这一行中的所有“中文及常用中文标点”片段
        fragments = re.findall(r"[\u4e00-\u9fff，。？！：；、“”‘’…（）《》【】]+", line)
        if fragments:
            # 把该行所有中文片段拼起来作为这一行的内容
            cn_line = "".join(fragments).strip()
            if cn_line:
                lines.append(cn_line)

    # 4. 用换行拼接，去掉首尾空白
    result = "\n".join(lines).strip()

    # 5. 兜底：如果真的一行中文都没有，就退回到简单的去 think 结果
    if not result:
        result = cleaned.strip()

    return {"result": result}


if __name__ == "__main__":
    # 简单本地测试：从 tests/input.txt 读取 JSON，输出到控制台
    import json
    import os

    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(base_dir, "input.txt")

    if os.path.exists(input_path):
        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        raw_text = data.get("text", "")
        out = main(raw_text)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("未找到 input.txt，直接退出。")
