@echo off
chcp 65001 >nul
:: 【关键】用 title 命令设置标题栏内容，把想突出的程序名放最前面
title Python WeChat Bot EM - Project Venv

:: 切换到项目目录
cd /d "d:\develop\python\小龙\wxauto-bot-v4"

:: 检查虚拟环境是否存在
if not exist "venv\Scripts\activate.bat" (
    echo 错误：虚拟环境不存在，请先创建虚拟环境
    echo 运行命令：python -m venv venv
    pause
    exit /b 1
)

:: 激活项目虚拟环境
call "venv\Scripts\activate.bat"

:: 运行微信机器人脚本
echo 启动微信机器人...
echo 注意：请确保微信已登录并且版本匹配
echo.
python wechat_auto_bot_em.py

:: 如果脚本意外退出，暂停以查看错误信息
if errorlevel 1 (
    echo.
    echo 程序异常退出，错误代码：%errorlevel%
    pause
)
