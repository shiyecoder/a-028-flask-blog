# -*- coding: utf-8 -*-
"""Flask 应用入口：注册蓝图、CORS、静态资源。
启动：python app.py   监听 0.0.0.0:5050
"""
import os
import sys
import traceback
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS

# 兼容当前目录导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from routes.auth import bp as auth_bp
from routes.upload import bp as upload_bp, register_static
from routes.menu import bp as menu_bp
from routes.role import bp as role_bp
from routes.user import bp as user_bp
from routes.article import bp as article_bp
from routes.category import bp as cate_bp, bp_tag as tag_bp
from routes.comment import bp as comment_bp
from routes.notice import bp as notice_bp, bp_banner as banner_bp
from routes.feedback import bp as fb_bp, bp_log as log_bp
from routes.dashboard import bp as dash_bp
from routes.profile import bp as profile_bp
from routes.front import bp as front_bp


def create_app():
    app = Flask(__name__, static_folder=None)
    CORS(app, supports_credentials=True)

    # 注册蓝图
    for bp in [auth_bp, upload_bp, menu_bp, role_bp, user_bp, article_bp,
               cate_bp, tag_bp, comment_bp, notice_bp, banner_bp,
               fb_bp, log_bp, dash_bp, profile_bp, front_bp]:
        app.register_blueprint(bp)

    # 上传文件静态访问
    register_static(app)

    # 前端静态目录（frontend/）
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')
    frontend_dir = os.path.abspath(frontend_dir)

    @app.route('/')
    def index():
        return send_from_directory(frontend_dir, 'index.html')

    @app.route('/<path:filename>')
    def static_file(filename):
        full = os.path.join(frontend_dir, filename)
        if os.path.isfile(full):
            return send_from_directory(frontend_dir, filename)
        # SPA 404 fallback：默认返回 index
        return send_from_directory(frontend_dir, 'index.html')

    @app.errorhandler(Exception)
    def err(e):
        traceback.print_exc()
        return jsonify({'code': 500, 'msg': str(e), 'data': None}), 200

    return app


if __name__ == '__main__':
    app = create_app()
    print(f'Server starting on http://127.0.0.1:{config.SERVER_PORT}')
    app.run(host=config.SERVER_HOST, port=config.SERVER_PORT, debug=False)
