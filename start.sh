#!/bin/bash

# 验证码管理系统启动脚本

echo "验证码管理系统启动脚本"
echo "======================="

# 检查Python是否安装
if ! command -v python3 &> /dev/null
then
    echo "错误: Python3 未安装，请先安装Python3"
    exit 1
fi

# 检查虚拟环境是否存在，如果不存在则创建
if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "错误: 创建虚拟环境失败"
        exit 1
    fi
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "错误: 激活虚拟环境失败"
    exit 1
fi

# 升级pip
echo "升级pip..."
pip install --upgrade pip

# 安装依赖
echo "安装项目依赖..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "错误: 安装依赖失败"
    exit 1
fi

# 提示用户是否在开发模式下运行
echo ""
echo "您是否要在开发模式下运行？(y/n)"
echo "开发模式下将启用调试功能，不建议在生产环境使用。"
read -p "选择: " dev_mode

# 设置环境变量
if [ "$dev_mode" = "y" ] || [ "$dev_mode" = "Y" ]; then
    export FLASK_CONFIG=development
    echo "已设置为开发模式"
else
    export FLASK_CONFIG=production
    echo "已设置为生产模式"
fi

# 启动应用
echo ""
echo "启动验证码管理系统..."
echo "请确保已在阿里云轻量应用服务器的安全组中开放了相应端口"

# 检查是否有自定义端口
if [ -f ".env" ]; then
    # 尝试从.env文件读取端口
    PORT=$(grep PORT .env | cut -d '=' -f2)
    if [ ! -z "$PORT" ]; then
        echo "使用自定义端口: $PORT"
    else
        PORT=5000
        echo "使用默认端口: 5000"
    fi
else
    PORT=5000
    echo "使用默认端口: 5000"
fi

# 启动应用
python app.py
