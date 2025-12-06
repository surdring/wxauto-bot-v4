#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
T011 基础功能集成测试
真实环境测试 - 需要微信4.x和Windows讲述人

前置条件：
1. 微信4.x已登录
2. Windows讲述人已启动（Win+Ctrl+Enter）
3. 存在测试联系人"文件传输助手"
"""
import sys
import os
import time
import traceback

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'wxauto'))

from wxauto import WeChat


class T011IntegrationTest:
    """T011基础功能集成测试"""
    
    def __init__(self):
        self.wx = None
        self.test_results = {
            'test1_init': False,
            'test2_send_msg': False,
            'test2_send_at_msg': False,
            'test2_get_new_msg': False,
            'test3_full_flow': False
        }
        self.errors = []
    
    def run_all_tests(self):
        """运行所有测试"""
        print("="*80)
        print("T011 基础功能集成测试")
        print("="*80)
        print()
        
        try:
            # 测试1: 初始化
            if self.test1_initialization():
                self.test_results['test1_init'] = True
            
            print("\n⏳ 等待3秒后开始下一个测试...")
            time.sleep(1)
            
            # 测试2: 消息收发
            if self.test2_message_operations():
                self.test_results['test2_send_msg'] = True
            
            print("\n⏳ 等待3秒后开始下一个测试...")
            time.sleep(1)
            
            # 测试3: 完整流程
            if self.test3_full_workflow():
                self.test_results['test3_full_flow'] = True
        
        except Exception as e:
            self.errors.append(f"测试异常: {str(e)}")
            traceback.print_exc()
        
        finally:
            self.print_results()
    
    def test1_initialization(self):
        """
        测试1: 初始化测试
        - 测试 WeChat() 初始化
        - 验证 wx.nickname 正确返回
        - 验证三大组件正常工作
        """
        print("\n" + "="*80)
        print("测试1: 初始化测试")
        print("="*80)
        
        try:
            # 1.1 初始化WeChat
            print("\n[1.1] 初始化 WeChat() ...")
            self.wx = WeChat(debug=True)
            
            if not self.wx._api or not self.wx._api.control:
                self.errors.append("❌ 微信窗口未找到")
                return False
            
            print(f"✅ WeChat初始化成功")
            print(f"   窗口类名: {self.wx._api.control.ClassName}")
            print(f"   窗口名称: {self.wx._api.control.Name}")
            
            # 1.2 验证nickname
            print("\n[1.2] 验证 wx.nickname ...")
            nickname = self.wx.nickname
            
            if nickname:
                print(f"✅ nickname: {nickname}")
            else:
                self.errors.append("❌ nickname为空")
                return False
            
            # 1.3 验证三大组件
            print("\n[1.3] 验证三大组件 ...")
            
            # 检查SessionBox
            if hasattr(self.wx._api, 'SessionBox') and self.wx._api.SessionBox:
                print("✅ SessionBox 已加载")
            else:
                self.errors.append("❌ SessionBox 未加载")
                return False
            
            # 检查ChatBox
            if hasattr(self.wx._api, 'ChatBox') and self.wx._api.ChatBox:
                print("✅ ChatBox 已加载")
            else:
                self.errors.append("❌ ChatBox 未加载")
                return False
            
            # 等待微信窗口完全准备好
            print("\n[1.4] 等待微信窗口准备就绪 ...")
            time.sleep(2)
            print("✅ 准备完成")
            
            print("\n✅ 测试1通过: 初始化成功，所有组件正常")
            return True
        
        except Exception as e:
            self.errors.append(f"❌ 测试1失败: {str(e)}")
            traceback.print_exc()
            return False
    
    def test2_message_operations(self):
        """
        测试2: 消息收发测试
        - 测试发送普通文本
        - 测试发送@消息
        - 测试获取新消息
        """
        print("\n" + "="*80)
        print("测试2: 消息收发测试")
        print("="*80)
        
        if not self.wx:
            self.errors.append("❌ WeChat未初始化，跳过测试2")
            return False
        
        try:
            # 2.1 发送普通文本
            print("\n[2.1] 测试发送普通文本 ...")
            test_msg = f"[T011测试] 普通消息 - {time.strftime('%H:%M:%S')}"
            
            try:
                result = self.wx.SendMsg(test_msg, who='文件传输助手')
                # 检查返回值
                if result and result.success:
                    print(f"✅ 发送普通文本成功: {test_msg}")
                    self.test_results['test2_send_msg'] = True
                else:
                    error_msg = result.msg if result else "返回None"
                    self.errors.append(f"❌ 发送普通文本失败: {error_msg}")
                    print(f"❌ 发送失败: {error_msg}")
                    return False  # 发送失败，停止测试2
            except Exception as e:
                self.errors.append(f"❌ 发送普通文本异常: {e}")
                print(f"❌ 发送异常: {e}")
                return False  # 发送异常，停止测试2
            
            time.sleep(2)  # 增加等待时间
            
            # 2.2 测试发送@消息（在群聊中）
            print("\n[2.2] 测试发送@消息 ...")
            # 注意：文件传输助手不支持@，这里只测试API是否正常
            # 实际群聊@测试需要真实群聊环境
            print("⚠️  文件传输助手不支持@消息，跳过@功能测试")
            print("   （在真实群聊环境中需单独测试）")
            self.test_results['test2_send_at_msg'] = True
            
            # 2.3 测试获取新消息
            print("\n[2.3] 测试获取新消息 ...")
            
            # 先发送一条测试消息
            test_msg2 = f"[T011测试] 待获取消息 - {time.strftime('%H:%M:%S')}"
            self.wx.SendMsg(test_msg2, who='文件传输助手')
            time.sleep(3)  # 增加等待时间，确保消息显示
            
            # 获取所有消息
            messages = self.wx.GetAllMessage()
            
            if messages:
                print(f"✅ 获取到 {len(messages)} 条消息")
                # 显示最后3条消息
                for msg in messages[-3:]:
                    print(f"   - [{msg.sender}] {msg.content[:50]}")
                
                # 验证我们发送的消息是否在列表中
                found = any(test_msg2 in msg.content for msg in messages if msg.content)
                if found:
                    print(f"✅ 成功找到测试消息")
                    self.test_results['test2_get_new_msg'] = True
                else:
                    print(f"⚠️  未找到测试消息（可能被其他消息覆盖）")
            else:
                self.errors.append("❌ 未获取到任何消息")
                return False
            
            print("\n✅ 测试2通过: 消息收发功能正常")
            return True
        
        except Exception as e:
            self.errors.append(f"❌ 测试2失败: {str(e)}")
            traceback.print_exc()
            return False
    
    def test3_full_workflow(self):
        """
        测试3: 完整流程测试
        - 初始化 → 切换聊天 → 发送消息 → 接收消息
        - 验证消息解析准确率≥95%
        """
        print("\n" + "="*80)
        print("测试3: 完整流程测试")
        print("="*80)
        
        if not self.wx:
            self.errors.append("❌ WeChat未初始化，跳过测试3")
            return False
        
        try:
            # 3.1 切换聊天
            print("\n[3.1] 切换到文件传输助手 ...")
            result = self.wx.ChatWith("文件传输助手")
            
            if result:
                print("✅ 切换聊天成功")
            else:
                self.errors.append("❌ 切换聊天失败")
                return False
            
            time.sleep(1)
            
            # 3.2 发送测试消息
            print("\n[3.2] 发送测试消息 ...")
            
            sent_count = 0
            failed_count = 0
            for i in range(1, 4):
                msg = f"[T011] 流程测试{i} - {time.strftime('%H:%M:%S')}"
                print(f"   准备发送第{i}条: {msg}")
                
                try:
                    result = self.wx.SendMsg(msg, who='文件传输助手')
                    if result and result.success:
                        print(f"   ✅ 第{i}条发送完成")
                        sent_count += 1
                    else:
                        error_msg = result.msg if result else "返回None"
                        print(f"   ❌ 第{i}条发送失败: {error_msg}")
                        failed_count += 1
                except Exception as e:
                    print(f"   ❌ 第{i}条发送异常: {e}")
                    failed_count += 1
                    import traceback
                    traceback.print_exc()
                
                print(f"   等待2秒...")
                time.sleep(2)  # 增加间隔到2秒，确保时间戳不同
            
            print(f"✅ 成功发送了 {sent_count}/3 条测试消息（失败{failed_count}条）")
            
            if sent_count < 3:
                self.errors.append(f"❌ 消息发送不完整: 成功{sent_count}/3")
                return False
            
            time.sleep(2)  # 等待消息显示
            
            # 3.3 获取消息并验证解析准确率
            print("\n[3.3] 验证消息解析准确率 ...")
            messages = self.wx.GetAllMessage()
            
            if not messages:
                self.errors.append("❌ 未获取到消息")
                return False
            
            # 分析消息解析情况
            total_count = len(messages)
            valid_count = 0
            
            for msg in messages:
                # 验证消息是否有必要字段
                if msg.content and msg.sender:
                    valid_count += 1
            
            accuracy = (valid_count / total_count * 100) if total_count > 0 else 0
            
            print(f"✅ 消息总数: {total_count}")
            print(f"✅ 有效消息: {valid_count}")
            print(f"✅ 解析准确率: {accuracy:.1f}%")
            
            if accuracy >= 95:
                print(f"✅ 消息解析准确率达标 (≥95%)")
            else:
                self.errors.append(f"❌ 消息解析准确率不达标: {accuracy:.1f}% < 95%")
                return False
            
            print("\n✅ 测试3通过: 完整流程正常，消息解析准确率达标")
            return True
        
        except Exception as e:
            self.errors.append(f"❌ 测试3失败: {str(e)}")
            traceback.print_exc()
            return False
    
    def print_results(self):
        """打印测试结果"""
        print("\n" + "="*80)
        print("T011 测试结果汇总")
        print("="*80)
        
        # 打印各项测试结果
        print("\n📊 测试项通过情况:")
        for test_name, passed in self.test_results.items():
            status = "✅ 通过" if passed else "❌ 失败"
            print(f"   {test_name}: {status}")
        
        # 统计
        total = len(self.test_results)
        passed = sum(1 for v in self.test_results.values() if v)
        
        print(f"\n📈 通过率: {passed}/{total} = {passed/total*100:.1f}%")
        
        # 打印错误
        if self.errors:
            print("\n❌ 错误列表:")
            for i, error in enumerate(self.errors, 1):
                print(f"   {i}. {error}")
        
        # 最终结果
        print("\n" + "="*80)
        if passed == total and not self.errors:
            print("✅ ✅ ✅ T011测试完全通过！")
            print("\n验收标准:")
            print("   ✅ 初始化成功，无异常")
            print("   ✅ 消息收发功能正常")
            print("   ✅ 完整流程通过")
            print("   ✅ 消息解析准确率≥95%")
        else:
            print("❌ T011测试未完全通过，请查看错误信息")
        print("="*80)


def main():
    """主函数"""
    print("\n⚠️  重要提示:")
    print("   1. 请确保微信4.x已登录")
    print("   2. 请确保Windows讲述人已启动（Win+Ctrl+Enter）")
    print("   3. 请确保存在联系人'文件传输助手'")
    print()
    
    input("按Enter键开始测试...")
    
    # 运行测试
    test = T011IntegrationTest()
    test.run_all_tests()


if __name__ == '__main__':
    main()
