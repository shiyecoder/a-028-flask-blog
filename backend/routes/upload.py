# -*- coding: utf-8 -*-
"""文件上传：单图片上传，保存到 D 盘项目同名目录的 uploads 子目录。"""
import os
import time
import uuid
from flask import Blueprint, request, send_from_directory
from utils import ok, fail
import config

bp = Blueprint('upload', __name__, url_prefix='/api')


@bp.route('/upload', methods=['POST'])
def upload():
    """接收 multipart/form-data 字段 file，返回访问 URL。"""
    f = request.files.get('file')
    if not f:
        return fail('未接收到文件')
    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in config.ALLOWED_IMAGE_EXT:
        return fail('不允许的文件类型')
    name = time.strftime('%Y%m%d') + '_' + uuid.uuid4().hex[:10] + ext
    save_path = os.path.join(config.UPLOAD_DIR, name)
    f.save(save_path)
    url = '/uploads/' + name
    return ok({'url': url, 'name': name})


def register_static(app):
    """注册 /uploads 静态访问路由。"""
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        return send_from_directory(config.UPLOAD_DIR, filename)
