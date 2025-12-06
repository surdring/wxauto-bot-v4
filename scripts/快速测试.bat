@echo off
chcp 65001 >nul
echo.
echo ============================================================
echo 微信4.1.2适配器快速测试
echo ============================================================
echo.
echo 请确保：
echo 1. 微信4.1.2已打开
echo 2. 微信已登录
echo.
pause
echo.
echo 开始测试...
echo.
.\venv\Scripts\python.exe wechat_universal_adapter.py
pause
