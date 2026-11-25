# -*- coding: utf-8 -*-
"""项目配置：数据库连接、上传目录、JWT 密钥、监听端口等。"""
import os

# ====== MySQL 配置 ======
MYSQL_HOST = '127.0.0.1'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '123456'
MYSQL_DB = 'python_blog'
MYSQL_CHARSET = 'utf8mb4'

# ====== JWT ======
JWT_SECRET = 'python-blog-secret-2026'
JWT_ALGORITHM = 'HS256'
JWT_EXPIRE_HOURS = 24 * 7

# ====== 上传目录 ======
# 放项目根目录下的 uploads（backend 的上一级），不写死盘符，换机器也能跑
UPLOAD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_DIR = os.path.join(UPLOAD_ROOT, 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 允许的图片后缀
ALLOWED_IMAGE_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}

# 监听端口
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5050
