#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
持续监控微信窗口，检测何时出现mmui控件
"""
import uiautomation as auto
import time
from datetime import datetime

def check_for_mmui():
    """检查当前是否有mmui窗口"""
    for window in auto.GetRootControl().GetChildren():
        try:
            name = window.Name
            class_name = window.ClassName
            
            if name and ("微信" in name or "WeChat" in name):
                if "Windsurf" not in name and "wxauto" not in name:
                    rect = window.BoundingRectangle
                    size = f"{rect.right-rect.left}x{rect.bottom-rect.top}"
                    
                    # 检查是否是mmui
                    if 'mmui' in class_name:
                        return {
                            'found': True,
                            'name': name,
                            'class': class_name,
                            'size': size,
                            'window': window
                        }
                    
                    # 即使不是mmui，也记录当前状态
                    return {
                        'found': False,
                        'name': name,
                        'class': class_name,
                        'size': size,
                        'window': window
                    }
        except:
            pass
    
    return None

def main():
    print("="*70)
    print("持续监控mmui窗口")
    print("="*70)
    print("\n说明:")
    print("这个脚本会每3秒检查一次微信窗口，寻找mmui控件")
    print("请在运行期间尝试:")
    print("  1. 最大化微信窗口")
    print("  2. 调整窗口大小到936x600")
    print("  3. 打开不同的聊天")
    print("  4. 切换不同的Tab（聊天/通讯录/收藏）")
    print("  5. 等待几分钟")
    print("\n按 Ctrl+C 停止监控\n")
    print("="*70 + "\n")
    
    last_state = None
    check_count = 0
    
    try:
        while True:
            check_count += 1
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            result = check_for_mmui()
            
            if result:
                state_key = f"{result['class']}_{result['size']}"
                
                # 只在状态变化时打印
                if state_key != last_state:
                    print(f"\n[{timestamp}] 窗口状态变化:")
                    print(f"  名称: {result['name']}")
                    print(f"  类名: {result['class']}")
                    print(f"  大小: {result['size']}")
                    
                    if result['found']:
                        print(f"  🎉🎉🎉 找到mmui窗口！")
                        print("\n详细信息:")
                        
                        # 深度检查mmui控件
                        window = result['window']
                        try:
                            # 查找会话列表
                            session_list = window.Control(searchDepth=15, AutomationId="session_list")
                            if session_list.Exists(maxSearchSeconds=1):
                                print("  ✅ 找到 session_list")
                                sessions = session_list.GetChildren()
                                print(f"  ✅ 有 {len(sessions)} 个会话")
                            
                            # 查找消息列表
                            message_list = window.Control(searchDepth=15, AutomationId="chat_message_list")
                            if message_list.Exists(maxSearchSeconds=1):
                                print("  ✅ 找到 chat_message_list")
                        except:
                            pass
                        
                        print("\n🎊 成功！现在可以使用wxauto了！")
                        print("建议: 保持当前窗口状态不变")
                        break
                    else:
                        print(f"  ⏳ 还是Qt窗口，继续等待...")
                    
                    last_state = state_key
                else:
                    # 每30次检查显示一次进度
                    if check_count % 10 == 0:
                        print(f"[{timestamp}] 检查 #{check_count}: {result['class']} {result['size']}")
            else:
                print(f"[{timestamp}] 未找到微信窗口")
            
            time.sleep(3)
    
    except KeyboardInterrupt:
        print("\n\n监控已停止")
        print(f"共检查了 {check_count} 次")
        print("\n结论:")
        if last_state and 'mmui' not in last_state:
            print("❌ 未发现mmui窗口")
            print("\n可能的原因:")
            print("1. 需要特殊的操作步骤才能触发mmui")
            print("2. 需要特定的微信设置")
            print("3. 或者你的版本确实不支持")
            print("\n建议: 回忆早上具体做了什么操作")
        else:
            print("✅ 找到了mmui窗口")

if __name__ == "__main__":
    main()
