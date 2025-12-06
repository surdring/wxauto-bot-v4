@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Phase 4: 多对象消息监听 - 测试启动
echo ========================================
echo.
echo 前置条件检查：
echo   ✅ 1. 微信4.x已登录
echo   ✅ 2. Windows讲述人已启动（Win+Ctrl+Enter）
echo   ✅ 3. 监听列表中的联系人存在
echo.
echo 按任意键开始测试...
pause >nul

cd /d "%~dp0"

echo.
echo 正在启动测试...
echo.

python test_phase4_listen_full.py

echo.
echo ========================================
echo   测试结束
echo ========================================
echo.
echo 日志文件: test_phase4.log
echo.
pause
