"""
启动微信4.x并启用Qt可访问性
设置 QT_USE_NATIVE_WINDOWS=1 和 QT_ACCESSIBILITY=1 环境变量
"""
import os
import subprocess
import time
import winreg

def get_wechat_path_from_registry():
    """从注册表获取微信4.x安装路径"""
    try:
        # 微信4.x的注册表路径
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Tencent\Weixin")
        install_path, _ = winreg.QueryValueEx(key, "InstallPath")
        winreg.CloseKey(key)
        
        # 微信4.x使用Weixin.exe
        wechat_exe = os.path.join(install_path, "Weixin.exe")
        if os.path.exists(wechat_exe):
            return wechat_exe
    except:
        pass
    
    return None

def start_wechat_with_accessibility():
    """启动微信并启用可访问性"""
    
    # 1. 先从注册表获取
    wechat_path = get_wechat_path_from_registry()
    
    # 2. 如果注册表没有，尝试常见路径
    if not wechat_path:
        wechat_paths = [
            r"C:\Program Files\Tencent\Weixin\Weixin.exe",
            r"C:\Program Files (x86)\Tencent\Weixin\Weixin.exe",
            r"D:\Program Files\Tencent\Weixin\Weixin.exe",
        ]
        
        for path in wechat_paths:
            if os.path.exists(path):
                wechat_path = path
                break
    
    # 3. 如果还是没找到，让用户手动输入
    if not wechat_path:
        print("❌ 未找到微信安装路径")
        print("\n请输入微信的完整路径（例如：C:\\Program Files\\Tencent\\Weixin\\WeChat.exe）")
        wechat_path = input("路径: ").strip().strip('"')
        
        if not os.path.exists(wechat_path):
            print(f"❌ 路径不存在: {wechat_path}")
            return False
    
    print(f"✅ 找到微信: {wechat_path}")
    print("\n⚠️  请先关闭已运行的微信！")
    print("按回车继续...")
    input()
    
    # 设置环境变量
    env = os.environ.copy()
    env['QT_USE_NATIVE_WINDOWS'] = '1'
    env['QT_ACCESSIBILITY'] = '1'  # 额外的Qt可访问性开关
    
    print("\n正在启动微信（启用可访问性）...")
    print("环境变量:")
    print("  QT_USE_NATIVE_WINDOWS=1")
    print("  QT_ACCESSIBILITY=1")
    print(f"\n执行命令: {wechat_path}")
    
    try:
        # 启动微信
        process = subprocess.Popen(
            [wechat_path],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NEW_CONSOLE  # 创建新控制台
        )
        
        # 等待2秒检查是否启动成功
        print("\n等待微信启动...")
        time.sleep(2)
        
        # 检查进程是否还在运行
        if process.poll() is None:
            print("✅ 微信进程已启动！")
            print(f"   进程ID: {process.pid}")
            
            print("\n现在可以:")
            print("1. 等待微信完全启动并登录")
            print("2. 运行 探索qt控件结构.py 查看是否能读取控件")
            print("3. 如果成功，微信将支持UIAutomation！")
            
            return True
        else:
            # 进程已退出
            stdout, stderr = process.communicate()
            print("❌ 微信启动后立即退出")
            if stderr:
                print(f"错误信息: {stderr.decode('gbk', errors='ignore')}")
            
            print("\n可能的原因:")
            print("1. 微信已经在运行（请完全关闭后重试）")
            print("2. 环境变量冲突")
            print("3. 权限问题")
            
            return False
        
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*60)
    print("微信4.x Qt可访问性启动器")
    print("="*60)
    print("\n说明:")
    print("此脚本会设置环境变量启动微信4.x，尝试启用UIAutomation支持")
    print("注意：目前测试发现部分微信4.x版本不支持UIAutomation")
    print("\n" + "="*60 + "\n")
    
    start_wechat_with_accessibility()
