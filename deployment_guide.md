# 验证码管理系统 - 阿里云轻量应用服务器部署指南

本指南将详细介绍如何在阿里云轻量应用服务器上部署和运行验证码管理系统。

## 一、服务器准备

### 1. 阿里云轻量应用服务器配置要求

- 推荐配置：1核2G内存或更高
- 操作系统：Ubuntu 20.04 LTS 或 CentOS 7
- 带宽：1Mbps或更高
- 存储：20GB SSD或更高

### 2. 安全组设置

1. 登录阿里云轻量应用服务器控制台
2. 选择您的服务器实例
3. 点击「防火墙」选项卡
4. 添加以下规则：
   - 端口：`5000`（或您在配置中设置的端口），协议：`TCP`，授权对象：`0.0.0.0/0`
   - 端口：`22`（SSH），协议：`TCP`，授权对象：`您的IP地址`（为安全起见，限制为固定IP）

## 二、服务器环境配置

### 方法一：Ubuntu 20.04 LTS

1. **连接服务器**
```bash
ssh root@您的服务器IP
```

2. **更新系统包**
```bash
apt update && apt upgrade -y
```

3. **安装Python和pip**
```bash
apt install -y python3 python3-pip python3-venv
```

### 方法二：CentOS 7

1. **连接服务器**
```bash
ssh root@您的服务器IP
```

2. **更新系统包**
```bash
yum update -y
```

3. **安装Python和pip**
```bash
yum install -y python3 python3-pip
pip3 install --upgrade pip
```

## 三、部署应用

1. **创建项目目录**
```bash
mkdir -p /opt/verification-code-system
cd /opt/verification-code-system
```

2. **创建虚拟环境**
```bash
python3 -m venv venv
```

3. **激活虚拟环境**
```bash
# Ubuntu
. venv/bin/activate

# CentOS
source venv/bin/activate
```

4. **克隆或上传项目文件**

   方法A：通过Git克隆（如果有远程仓库）
   ```bash
   apt install -y git  # 安装Git（如果没有）
   git clone 您的仓库地址 .
   ```

   方法B：通过SFTP上传文件（推荐）
   - 使用SFTP客户端（如FileZilla、WinSCP）连接到服务器
   - 将本地项目文件上传到`/opt/verification-code-system`目录

5. **安装依赖**
```bash
pip install -r requirements.txt
```

6. **设置环境变量（可选）**

   创建`.env`文件（不包含在代码仓库中）：
   ```bash
   nano .env
   ```

   添加以下内容（根据需要修改）：
   ```
   # 可选：自定义密钥
   SECRET_KEY=your_secure_secret_key_here
   
   # 可选：自定义端口
   PORT=5000
   
   # 可选：启用API密钥验证
   API_KEY=your_secure_api_key_here
   
   # 可选：设置为生产环境
   FLASK_CONFIG=production
   ```

   保存并退出：按`Ctrl+O`，然后按`Enter`，再按`Ctrl+X`。

## 四、配置Gunicorn（生产环境推荐）

对于生产环境，建议使用Gunicorn作为WSGI服务器，而不是直接使用Flask的开发服务器。

1. **安装Gunicorn**
```bash
pip install gunicorn
```

2. **创建启动脚本**
```bash
nano start.sh
```

添加以下内容：
```bash
#!/bin/bash

# 激活虚拟环境
cd /opt/verification-code-system
source venv/bin/activate

# 加载环境变量（如果存在.env文件）
if [ -f .env ]; then
  export $(cat .env | grep -v '^#' | xargs)
fi

# 使用Gunicorn启动应用
gunicorn --bind 0.0.0.0:5000 --workers 3 app:app
```

保存并退出，然后设置脚本为可执行：
```bash
chmod +x start.sh
```

## 五、配置Supervisor（保持服务运行）

为了确保应用在服务器重启后自动运行，并在崩溃时自动重启，我们使用Supervisor。

1. **安装Supervisor**
```bash
# Ubuntu
apt install -y supervisor

# CentOS
yum install -y epel-release
yum install -y supervisor
```

2. **创建Supervisor配置文件**
```bash
nano /etc/supervisor/conf.d/verification-code-system.conf
```

添加以下内容：
```ini
[program:verification-code-system]
command=/opt/verification-code-system/start.sh
directory=/opt/verification-code-system
user=root
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/opt/verification-code-system/logs/app.log
stderr_logfile=/opt/verification-code-system/logs/error.log
```

3. **创建日志目录**
```bash
mkdir -p /opt/verification-code-system/logs
```

4. **更新Supervisor配置**
```bash
supervisorctl reread
supervisorctl update
supervisorctl start verification-code-system
```

## 六、配置Nginx作为反向代理（推荐）

为了提供更好的性能和安全性，我们使用Nginx作为反向代理。

1. **安装Nginx**
```bash
# Ubuntu
apt install -y nginx

# CentOS
yum install -y nginx
```

2. **创建Nginx配置文件**
```bash
# Ubuntu
nano /etc/nginx/sites-available/verification-code-system

# CentOS
nano /etc/nginx/conf.d/verification-code-system.conf
```

添加以下内容：
```nginx
server {
    listen 80;
    server_name 您的域名或IP地址;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 可选：添加SSL配置（推荐）
    # 请参考下文的SSL配置部分
}
```

3. **启用配置（Ubuntu）**
```bash
ln -s /etc/nginx/sites-available/verification-code-system /etc/nginx/sites-enabled/
```

4. **检查Nginx配置**
```bash
nginx -t
```

5. **重启Nginx**
```bash
# Ubuntu
systemctl restart nginx

# CentOS
systemctl restart nginx
```

## 七、配置SSL证书（推荐）

为了安全通信，建议配置SSL证书启用HTTPS。

### 使用Let's Encrypt（免费SSL）

1. **安装Certbot**
```bash
# Ubuntu
apt install -y certbot python3-certbot-nginx

# CentOS
yum install -y certbot python3-certbot-nginx
```

2. **获取SSL证书**
```bash
certbot --nginx -d 您的域名
```

按照提示完成配置，Certbot会自动更新Nginx配置。

3. **测试自动更新**
```bash
certbot renew --dry-run
```

## 八、应用维护

### 查看应用日志
```bash
# 查看应用日志
cat /opt/verification-code-system/logs/app.log

# 查看错误日志
cat /opt/verification-code-system/logs/error.log
```

### 重启应用
```bash
supervisorctl restart verification-code-system
```

### 查看应用状态
```bash
supervisorctl status verification-code-system
```

### 定期清理数据库（建议）

创建清理脚本：
```bash
nano cleanup.py
```

添加以下内容：
```python
from app import app, db
from models import VerificationCode
from datetime import datetime, timedelta
from config import get_config

# 加载配置
config = get_config()

with app.app_context():
    # 计算过期时间
    expiration_date = datetime.utcnow() - timedelta(days=config.CODE_EXPIRATION_DAYS)
    
    # 删除过期的验证码
    expired_codes = VerificationCode.query.filter(VerificationCode.received_at < expiration_date).all()
    count = len(expired_codes)
    
    for code in expired_codes:
        db.session.delete(code)
    
    db.session.commit()
    print(f"已删除 {count} 条过期验证码")
```

设置定时任务：
```bash
crontab -e
```

添加以下内容（每天凌晨2点执行清理）：
```
0 2 * * * cd /opt/verification-code-system && source venv/bin/activate && python cleanup.py >> logs/cleanup.log 2>&1
```

## 九、访问应用

部署完成后，您可以通过以下方式访问应用：

- 使用HTTP：`http://您的服务器IP:5000`
- 如果配置了Nginx：`http://您的域名或IP地址`
- 如果配置了SSL：`https://您的域名`

## 十、故障排除

### 常见问题

1. **无法访问Web界面**
   - 检查服务器防火墙设置
   - 检查阿里云安全组配置
   - 检查应用是否正在运行：`supervisorctl status verification-code-system`

2. **API无法接收验证码**
   - 检查API URL是否正确
   - 检查请求格式是否符合要求
   - 检查应用日志是否有错误信息

3. **数据库相关问题**
   - 确保SQLite数据库文件有正确的权限
   - 检查数据库路径配置是否正确

4. **Nginx错误**
   - 检查Nginx配置文件语法：`nginx -t`
   - 查看Nginx错误日志：`cat /var/log/nginx/error.log`

如果遇到其他问题，请参考应用日志和系统日志进行排查。