from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import datetime
import os

# 导入配置
from config import get_config

# 创建Flask应用实例
app = Flask(__name__)

# 加载配置
config = get_config()
app.config.from_object(config)

# 初始化数据库
db = SQLAlchemy(app)

# 如果启用了CORS，添加CORS支持
if config.ENABLE_CORS:
    CORS(app)

# 导入模型和路由
from models import *
from routes import *

# 创建数据库
def create_db():
    with app.app_context():
        db.create_all()

if __name__ == '__main__':
    create_db()
    app.run(host=config.SERVER_HOST, port=config.SERVER_PORT, debug=app.config['DEBUG'])