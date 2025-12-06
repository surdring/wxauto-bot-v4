@echo off
setlocal enabledelayedexpansion

:: 设置控制台编码为UTF-8
chcp 65001 >nul 2>&1

:: 设置标题
title Python WeChat Bot EM

:: 切换到项目目录
cd /d "d:\develop\python\小龙\wxauto-bot-v4"

:: 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

:: 激活虚拟环境
call "venv\Scripts\activate.bat"

:: 显示启动信息
echo Starting WeChat Bot...
echo Note: Please ensure WeChat is logged in
echo.

:: 运行程序
python wechat_auto_bot_em.py

:: 检查退出代码
if !errorlevel! neq 0 (
    echo.
    echo Program exited with error code: !errorlevel!
    pause
)
