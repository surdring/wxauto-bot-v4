"""
最小可行示例：发送文件
目标：验证DROPFILES是否真的能工作
"""
import uiautomation as auto
import win32clipboard
import ctypes
import os
import time

def set_clipboard_files(paths):
    """设置剪贴板文件（复制自wxauto_old）"""
    for file in paths:
        if not os.path.exists(file):
            raise FileNotFoundError(f"file ({file}) not exists!")
    
    # DROPFILES结构体
    class DROPFILES(ctypes.Structure):
        _fields_ = [
            ("pFiles", ctypes.c_uint),
            ("x", ctypes.c_long),
            ("y", ctypes.c_long),
            ("fNC", ctypes.c_int),
            ("fWide", ctypes.c_bool),
        ]
    
    pDropFiles = DROPFILES()
    pDropFiles.pFiles = ctypes.sizeof(DROPFILES)
    pDropFiles.fWide = True
    metadata = bytes(pDropFiles)
    
    files = ("\0".join(paths)).replace("/", "\\")
    data = files.encode("U16")[2:] + b"\0\0"
    
    t0 = time.time()
    while True:
        if time.time() - t0 > 10:
            raise TimeoutError(f"设置剪贴板文件超时！ --> {paths}")
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, metadata + data)
            print("✅ 剪贴板设置成功")
            break
        except Exception as e:
            print(f"⚠️  剪贴板操作重试: {e}")
            pass
        finally:
            try:
                win32clipboard.CloseClipboard()
            except:
                pass

def test_send_file():
    """测试发送文件"""
    print("\n" + "="*70)
    print("最小测试：发送文件到微信")
    print("="*70)
    
    # 1. 找到微信窗口（微信4.x使用mmui::MainWindow）
    print("\n步骤1: 查找微信窗口...")
    
    # 直接使用mmui::MainWindow（基于实际经验）
    wechat = auto.WindowControl(ClassName="mmui::MainWindow", Name="微信")
    
    if wechat.Exists(maxSearchSeconds=2):
        print(f"✅ 找到微信窗口: {wechat.Name} (ClassName: {wechat.ClassName})")
    else:
        # 降级：搜索包含"微信"的窗口
        print("  未找到标准窗口，尝试搜索...")
        for window in auto.GetRootControl().GetChildren():
            if window.Name and "微信" in window.Name:
                wechat = window
                print(f"✅ 找到微信窗口: {window.Name} (ClassName: {window.ClassName})")
                break
        else:
            print("\n❌ 未找到微信窗口，请检查：")
            print("  1. 微信是否已经启动？")
            print("  2. 微信是否已经登录？")
            print("  3. 讲述人是否已启动？(Win+Ctrl+Enter)")
            return
    
    # 2. 找到输入框
    editbox = wechat.EditControl()
    if not editbox.Exists(0):
        print("❌ 未找到输入框")
        # 尝试打印所有EditControl
        print("\n所有EditControl:")
        for idx, edit in enumerate(wechat.GetChildren()):
            if edit.ControlType == auto.ControlType.EditControl:
                print(f"  {idx}. Name={edit.Name}, AutomationId={edit.AutomationId}")
        return
    print(f"✅ 找到输入框: {editbox}")
    
    # 3. 找到发送按钮
    print("\n步骤3: 查找发送按钮...")
    
    sendbtn = None
    
    # ⚠️ 发送按钮是TextControl，不是ButtonControl！
    print("  尝试方式1: TextControl(Name='发送(S)')")
    sendbtn = wechat.TextControl(Name="发送(S)")
    if sendbtn.Exists(0):
        print("  ✅ 方式1成功")
    else:
        print("  ❌ 方式1失败，尝试ButtonControl...")
        sendbtn = wechat.ButtonControl(Name="发送")
        if sendbtn.Exists(0):
            print("  ✅ ButtonControl方式成功")
        else:
            print("  ❌ ButtonControl方式也失败")
        
        # 打印所有可能的按钮
        print("\n  搜索所有控件（递归3层）...")
        
        def find_buttons(control, depth=0, max_depth=3):
            """递归查找所有按钮"""
            if depth > max_depth:
                return
            
            indent = "    " * depth
            try:
                # 打印所有控件
                if control.ControlType == auto.ControlType.ButtonControl:
                    print(f"{indent}[按钮] Name='{control.Name}', AutomationId='{control.AutomationId}', ClassName='{control.ClassName}'")
                    
                # 继续递归子控件
                for child in control.GetChildren():
                    find_buttons(child, depth + 1, max_depth)
            except:
                pass
        
        find_buttons(wechat)
        
        # 尝试其他可能的查找方式
        print("\n  尝试方式2: 搜索包含'发送'的按钮")
        for btn in auto.WalkControl(wechat):
            if btn.ControlType == auto.ControlType.ButtonControl:
                if btn.Name and "发送" in btn.Name:
                    sendbtn = btn
                    print(f"  ✅ 找到: Name='{btn.Name}', AutomationId='{btn.AutomationId}'")
                    break
        
        if not sendbtn or not sendbtn.Exists(0):
            print("\n❌ 未找到发送按钮，可能的原因：")
            print("  1. 发送按钮可能在工具栏里")
            print("  2. 可能需要先输入内容才会出现")
            print("  3. 按钮名称可能不是'发送'")
            print("\n尝试使用Enter键发送...")
            # 不返回，继续测试
    
    if sendbtn and sendbtn.Exists(0):
        print(f"✅ 找到发送按钮: {sendbtn}")
    
    # 4. 准备测试文件
    test_file = r"d:\develop\python\小龙\wxauto-bot\wxauto文件\ld.jpg"
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在: {test_file}")
        return
    print(f"✅ 测试文件: {test_file}")
    
    # 5. 设置剪贴板
    try:
        set_clipboard_files([test_file])
        print("✅ 文件已复制到剪贴板")
    except Exception as e:
        print(f"❌ 剪贴板操作失败: {e}")
        return
    
    time.sleep(1)
    
    # 6. 激活输入框
    print(f"\n输入框焦点状态: {editbox.HasKeyboardFocus}")
    if not editbox.HasKeyboardFocus:
        print("使用MiddleClick激活...")
        editbox.MiddleClick()
        time.sleep(0.5)
        print(f"激活后焦点状态: {editbox.HasKeyboardFocus}")
    
    # 7. 粘贴
    print("\n粘贴文件...")
    editbox.SendKeys("{Ctrl}v")
    time.sleep(2)
    
    # 8. 检查输入框内容
    try:
        value = editbox.GetValuePattern().Value
        print(f"输入框内容: {value}")
    except:
        print("⚠️  无法获取输入框内容")
    
    # 9. 发送
    print("\n按3秒后发送，请检查微信窗口是否有文件预览...")
    time.sleep(3)
    
    send = input("是否发送？(y/n): ")
    if send.lower() == 'y':
        sendbtn.Click()
        print("✅ 已点击发送按钮")
        time.sleep(2)
        
        # 检查是否发送成功
        try:
            value = editbox.GetValuePattern().Value
            if value:
                print(f"❌ 发送失败，输入框仍有内容: {value}")
            else:
                print("✅ 发送成功，输入框已清空")
        except:
            print("⚠️  无法检查发送状态")
    else:
        print("❌ 取消发送")

if __name__ == "__main__":
    test_send_file()
