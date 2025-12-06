"""
测试定时任务立即执行功能

运行方式：
cd d:\develop\python\小龙\wxauto-bot-v4
python scripts\clear_cache.py
python tests\test_scheduled_tasks.py

或者在监听对话中发送：!run
"""

import os
import sys
import logging

# 添加本地 wxauto 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wxauto_path = os.path.join(project_root, 'wxauto')
sys.path.insert(0, wxauto_path)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 导入业务模块
sys.path.insert(0, project_root)
from wechat_auto_bot_env_v4 import WeChatBot


def test_execute_scheduled_tasks():
    """测试立即执行定时任务"""
    logger.info("=" * 60)
    logger.info("测试：立即执行所有定时任务")
    logger.info("=" * 60)
    
    try:
        # 初始化机器人
        bot = WeChatBot()
        
        # 执行所有定时任务
        bot.execute_all_scheduled_tasks()
        
        logger.info("\n✅ 测试完成！")
        
    except KeyboardInterrupt:
        logger.info("\n测试中断")
    except Exception as e:
        logger.error(f"\n❌ 测试失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())


if __name__ == '__main__':
    test_execute_scheduled_tasks()
