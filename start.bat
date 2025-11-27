@echo off

:: 验证码管理系统启动脚本 (Windows版)

echo 验证码管理系统启动脚本
 echo =======================

:: 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: Python 未安装，请先安装Python
    pause
    exit /b 1
)

:: 检查虚拟环境是否存在，如果不存在则创建
if not exist "venv" (
    echo 创建Python虚拟环境...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo 错误: 创建虚拟环境失败
        pause
        exit /b 1
    )
)

:: 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo 错误: 激活虚拟环境失败
    pause
    exit /b 1
)

:: 升级pip
echo 升级pip...
pip install --upgrade pip

:: 安装依赖
echo 安装项目依赖...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo 错误: 安装依赖失败
    pause
    exit /b 1
)

:: 提示用户是否在开发模式下运行
echo.
echo 您是否要在开发模式下运行？(y/n)
echo 开发模式下将启用调试功能，不建议在生产环境使用。
set /p dev_mode="选择: "

:: 设置环境变量
if /i "%dev_mode%" equ "y" (
    set FLASK_CONFIG=development
    echo 已设置为开发模式
) else (
    set FLASK_CONFIG=production
    echo 已设置为生产模式
)

:: 启动应用
echo.
echo 启动验证码管理系统...
echo 请确保已在阿里云轻量应用服务器的安全组中开放了相应端口

:: 尝试从.env文件读取端口
set PORT=5000
if exist ".env" (
    for /f "tokens=2 delims==" %%a in ('findstr /i "PORT" .env') do set PORT=%%a
    echo 使用自定义端口: %PORT%
) else (
    echo 使用默认端口: 5000
)

:: 启动应用
python app.py

:: 暂停，等待用户按任意键继续
pause