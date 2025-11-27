import os
from datetime import timedelta

# 应用基础配置
class Config:
    # 应用设置
    APP_NAME = "验证码管理系统"
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.urandom(24)
    
    # 数据库设置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///verification_codes.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 服务器设置
    SERVER_HOST = '0.0.0.0'
    SERVER_PORT = int(os.environ.get('PORT', 5000))
    
    # 验证码设置
    MAX_CODES_TO_SHOW = 50  # 页面上显示的最大验证码数量
    CODE_EXPIRATION_DAYS = 7  # 验证码保留天数
    
    # API设置
    ENABLE_CORS = True  # 是否启用跨域资源共享
    API_PREFIX = '/api'  # API路径前缀
    
    # 安全设置
    ENABLE_API_KEY = False  # 是否启用API密钥验证
    API_KEY = os.environ.get('API_KEY') or 'default_api_key_change_in_production'  # 仅在ENABLE_API_KEY=True时使用

# 开发环境配置
class DevelopmentConfig(Config):
    DEBUG = True
    
# 生产环境配置
class ProductionConfig(Config):
    DEBUG = False
    
    # 生产环境建议更改以下设置
    # SECRET_KEY = 'your_secure_secret_key_here'
    # ENABLE_API_KEY = True
    # API_KEY = 'your_secure_api_key_here'

# 测试环境配置
class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # 使用内存数据库进行测试

# 根据环境变量选择配置
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# 获取当前配置
def get_config():
    config_name = os.environ.get('FLASK_CONFIG', 'default')
    return config_by_name[config_name]