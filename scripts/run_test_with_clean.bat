@echo off
chcp 65001 > nul
echo ================================================================================
echo 清除缓存并运行测试
echo ================================================================================
echo.

echo [步骤1/2] 清除Python缓存...
python "%~dp0clear_cache.py"
echo.

echo [步骤2/2] 运行测试...
cd /d "%~dp0..\tests"
python test_phase4_listen_full.py

pause
