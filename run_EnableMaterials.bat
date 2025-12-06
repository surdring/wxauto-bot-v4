@echo off
   :: 【关键】用 title 命令设置标题栏内容，把想突出的程序名放最前面
   title Python EnableMaterials.py - Conda Env
   
   :: 激活 Conda 环境（call 确保激活后后续命令在该环境执行）
   call "C:\anaconda3\condabin\conda.bat" activate flask_env
   
   :: 运行 Python 脚本（如果脚本不在当前目录，需先 cd 到对应路径）
   python EnableMaterials.py