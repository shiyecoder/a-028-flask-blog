# -*- coding: utf-8 -*-
"""个人中心：修改资料、修改密码、上传头像。"""
from flask import Blueprint, request, g
import bcrypt
from db import query_one, execute
from utils import ok, fail, login_required, write_log

bp = Blueprint('profile', __name__, url_prefix='/api/profile')


@bp.route('/update', methods=['POST'])
@login_required
def update_profile():
    d = request.get_json(force=True) or {}
    execute('UPDATE user SET nickname=%s,email=%s,intro=%s WHERE id=%s',
            (d.get('nickname', ''), d.get('email', ''), d.get('intro', ''), g.user['uid']))
    write_log('修改个人资料')
    return ok(msg='修改成功')


@bp.route('/change-pwd', methods=['POST'])
@login_required
def change_pwd():
    d = request.get_json(force=True) or {}
    old = d.get('oldPwd') or ''
    new = d.get('newPwd') or ''
    if len(new) < 6:
        return fail('新密码至少 6 位')
    row = query_one('SELECT password FROM user WHERE id=%s', (g.user['uid'],))
    try:
        if not bcrypt.checkpw(old.encode('utf-8'), row['password'].encode('utf-8')):
            return fail('原密码错误')
    except Exception:
        return fail('原密码错误')
    pwd = bcrypt.hashpw(new.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    execute('UPDATE user SET password=%s WHERE id=%s', (pwd, g.user['uid']))
    write_log('修改个人密码')
    return ok(msg='密码修改成功')


@bp.route('/avatar', methods=['POST'])
@login_required
def update_avatar():
    d = request.get_json(force=True) or {}
    url = d.get('avatar')
    if not url:
        return fail('请上传头像')
    execute('UPDATE user SET avatar=%s WHERE id=%s', (url, g.user['uid']))
    write_log('修改头像')
    return ok({'avatar': url}, '头像更新成功')
