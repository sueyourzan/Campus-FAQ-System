"""
后端业务服务层 - Flask应用入口
"""
import os
import sys

# 添加路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'algorithm'))
sys.path.insert(0, os.path.join(project_root, 'data'))

from flask import Flask
from flask_cors import CORS
from models import db


def create_app():
    """应用工厂函数"""
    app = Flask(__name__,
                template_folder=os.path.join(project_root, 'frontend'),
                static_folder=os.path.join(project_root, 'frontend'),
                static_url_path='')  # 静态文件URL前缀为空，直接访问css/xxx.css

    app.config['SECRET_KEY'] = 'campus-faq-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(project_root, "data", "campus_faq.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JSON_AS_ASCII'] = False

    db.init_app(app)
    CORS(app)

    # 注册路由
    from routes import register_routes
    register_routes(app)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    return app