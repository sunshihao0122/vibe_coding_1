@echo off
title 命令行生成器
echo ======================================
echo 启动命令行生成器 v1.0
echo ======================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误：未找到Python环境
    echo 请确保已安装Python 3.6或更高版本
    echo.
    pause
    exit /b 1
)

echo 正在启动程序...
echo.

REM 启动程序
python command_generator.py

if %errorlevel% neq 0 (
    echo.
    echo 程序运行出错，请检查错误信息
    pause
)