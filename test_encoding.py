# -*- coding: utf-8 -*-
print("测试中文编码")
print("启动微信机器人...")
print("注意：请确保微信已登录并且版本匹配")

# 测试导入
try:
    from EnableMaterials import execute_sql
    print("EnableMaterials 模块导入成功")
except Exception as e:
    print(f"EnableMaterials 导入失败: {e}")

try:
    from wechat_auto_bot_em import WeChatBot
    print("wechat_auto_bot_em 模块导入成功")
except Exception as e:
    print(f"wechat_auto_bot_em 导入失败: {e}")

print("测试完成")
