#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
启用Windows讲述人模式并测试UIAutomation
"""
import subprocess
import time
import uiautomation as auto

def enable_narrator():
    """启用Windows讲述人"""
    print("="*70)
    print("启用Windows讲述人模式")
    print("="*70 + "\n")
    
    print("正在启动讲述人...")
    try:
        # 启动讲述人
        subprocess.Popen(['Narrator.exe'])
        print("✅ 讲述人已启动")
        print("\n⚠️ 讲述人会朗读屏幕内容，可能比较吵")
        print("   可以按 Ctrl 暂停朗读")
        print("   按 Win+Ctrl+Enter 关闭讲述人")
        
        return True
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return False

def wait_for_narrator():
    """等待讲述人完全启动"""
    print("\n正在等待讲述人初始化（10秒）...")
    for i in range(10, 0, -1):
        print(f"  {i}秒...", end='\r')
        time.sleep(1)
    print("\n✅ 等待完成\n")

def test_wechat_controls():
    """测试能否访问微信控件"""
    print("="*70)
    print("测试微信UIAutomation")
    print("="*70 + "\n")
    
    # 方法1: 查找mmui::MainWindow
    print("方法1: 直接查找mmui::MainWindow")
    mmui_window = auto.WindowControl(searchDepth=1, ClassName="mmui::MainWindow")
    if mmui_window.Exists(1):
        print("✅ 找到mmui::MainWindow！")
        print(f"   窗口名: {mmui_window.Name}")
        print(f"   大小: {mmui_window.BoundingRectangle}")
        return True
    else:
        print("❌ 未找到mmui::MainWindow")
    
    # 方法2: 查找微信窗口并检查
    print("\n方法2: 检查微信窗口类名")
    wechat = auto.WindowControl(searchDepth=1, Name="微信")
    if wechat.Exists(1):
        print(f"✅ 找到微信窗口")
        print(f"   类名: {wechat.ClassName}")
        
        if 'mmui' in wechat.ClassName:
            print("   🎉 这是mmui窗口！")
            return True
        else:
            print("   ⚠️ 还是Qt窗口")
    
    # 方法3: 深度遍历
    print("\n方法3: 深度遍历查找mmui控件")
    if wechat.Exists(0):
        def find_mmui(control, depth=0):
            if depth > 15:
                return None
            try:
                if 'mmui' in control.ClassName.lower():
                    return control
                for child in control.GetChildren():
                    result = find_mmui(child, depth+1)
                    if result:
                        return result
            except:
                pass
            return None
        
        mmui = find_mmui(wechat)
        if mmui:
            print(f"✅ 找到mmui控件: {mmui.ClassName}")
            return True
        else:
            print("❌ 未找到mmui控件")
    
    return False

def main():
    print("\n🎯 启用讲述人模式测试微信UIAutomation\n")
    
    # 先测试当前状态
    print("="*70)
    print("步骤1: 测试当前状态（未启用讲述人）")
    print("="*70 + "\n")
    
    before_narrator = test_wechat_controls()
    
    if before_narrator:
        print("\n✅ 不需要讲述人就能访问mmui！")
        return
    
    # 启用讲述人
    print("\n" + "="*70)
    print("步骤2: 启用讲述人")
    print("="*70 + "\n")
    
    if not enable_narrator():
        return
    
    # 等待讲述人初始化
    wait_for_narrator()
    
    # 再次测试
    print("="*70)
    print("步骤3: 测试启用讲述人后的状态")
    print("="*70 + "\n")
    
    after_narrator = test_wechat_controls()
    
    # 总结
    print("\n" + "="*70)
    print("测试结果")
    print("="*70 + "\n")
    
    print(f"启用讲述人前: {'✅ 找到mmui' if before_narrator else '❌ 未找到mmui'}")
    print(f"启用讲述人后: {'✅ 找到mmui' if after_narrator else '❌ 未找到mmui'}")
    
    if not before_narrator and after_narrator:
        print("\n🎉🎉🎉 成功！讲述人模式是关键！")
        print("\n现在可以:")
        print("1. 保持讲述人开启")
        print("2. 运行wxauto代码")
        print("3. 实现完整的自动化功能")
        print("\n提示: 按 Ctrl 可以暂停讲述人朗读")
    elif after_narrator:
        print("\n✅ 本来就能访问mmui")
    else:
        print("\n❌ 启用讲述人也无效")
        print("可能需要:")
        print("1. 重启微信后再试")
        print("2. 或者你的版本确实不支持")

if __name__ == "__main__":
    main()
