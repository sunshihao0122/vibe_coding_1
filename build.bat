@echo off
echo ======================================
echo 命令行生成器打包脚本
echo ======================================
echo.

echo 正在检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo 错误：未找到Python环境，请先安装Python 3.6+
    pause
    exit /b 1
)

echo.
echo 正在安装PyInstaller...
pip install pyinstaller
if %errorlevel% neq 0 (
    echo 错误：PyInstaller安装失败
    pause
    exit /b 1
)

echo.
echo 正在打包程序...
pyinstaller --onefile --windowed --name="命令行生成器" command_generator.py

if %errorlevel% eq 0 (
    echo.
    echo ======================================
    echo 打包完成！
    echo 可执行文件位置：dist\命令行生成器.exe
    echo ======================================
    echo.
    echo 现在可以将exe文件复制到其他电脑上运行
    pause
) else (
    echo.
    echo 打包失败，请检查错误信息
    pause
)