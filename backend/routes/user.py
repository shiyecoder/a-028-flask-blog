# -*- coding: utf-8 -*-
"""用户管理：列表（搜索/分页）、启用禁用、重置密码、修改角色。"""
from flask import Blueprint, request
import bcrypt
from db import query_all, query_one, execute
from utils import ok, fail, admin_required, paginate, write_log

bp = Blueprint('user', __name__, url_prefix='/api/user')


@bp.route('/list', methods=['GET'])
@admin_required
def list_user():
    keyword = request.args.get('keyword', '').strip()
    role_id = request.args.get('roleId', '').strip()
    status = request.args.get('status', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND (u.username LIKE %s OR u.nickname LIKE %s OR u.email LIKE %s)'
        like = f'%{keyword}%'
        args += [like, like, like]
    if role_id:
        where += ' AND u.role_id=%s'
        args.append(role_id)
    if status != '':
        where += ' AND u.status=%s'
        args.append(status)
    sql_count = 'SELECT COUNT(*) AS cnt FROM user u' + where
    sql_list = ('SELECT u.id,u.username,u.nickname,u.email,u.avatar,u.intro,u.status,'
                'u.role_id,r.name AS role_name,u.created_at '
                'FROM user u LEFT JOIN role r ON u.role_id=r.id' + where + ' ORDER BY u.id DESC')
    return ok(paginate(sql_count, sql_list, tuple(args)))


@bp.route('/toggle-status', methods=['POST'])
@admin_required
def toggle_status():
    d = request.get_json(force=True) or {}
    execute('UPDATE user SET status=1-status WHERE id=%s', (d.get('id'),))
    write_log(f"切换用户状态 id={d.get('id')}")
    return ok(msg='操作成功')


@bp.route('/reset-pwd', methods=['POST'])
@admin_required
def reset_pwd():
    d = request.get_json(force=True) or {}
    pwd = bcrypt.hashpw(b'123456', bcrypt.gensalt()).decode('utf-8')
    execute('UPDATE user SET password=%s WHERE id=%s', (pwd, d.get('id')))
    write_log(f"重置用户密码 id={d.get('id')}")
    return ok(msg='密码已重置为 123456')


@bp.route('/set-role', methods=['POST'])
@admin_required
def set_role():
    d = request.get_json(force=True) or {}
    execute('UPDATE user SET role_id=%s WHERE id=%s', (d.get('roleId'), d.get('id')))
    write_log(f"修改用户角色 id={d.get('id')}")
    return ok(msg='修改成功')


@bp.route('/add', methods=['POST'])
@admin_required
def add_user():
    d = request.get_json(force=True) or {}
    if query_one('SELECT id FROM user WHERE username=%s', (d.get('username'),)):
        return fail('账号已存在')
    pwd = bcrypt.hashpw((d.get('password') or '123456').encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    execute('INSERT INTO user(username,password,nickname,email,role_id,status,avatar,created_at) '
            'VALUES(%s,%s,%s,%s,%s,1,%s,NOW())',
            (d.get('username'), pwd, d.get('nickname', ''), d.get('email', ''),
             d.get('roleId', 3), d.get('avatar', '/uploads/default_avatar.png')))
    write_log(f"新增用户: {d.get('username')}")
    return ok(msg='新增成功')


@bp.route('/delete', methods=['POST'])
@admin_required
def delete_user():
    d = request.get_json(force=True) or {}
    if d.get('id') == 1:
        return fail('超级管理员不可删除')
    execute('DELETE FROM user WHERE id=%s', (d.get('id'),))
    write_log(f"删除用户 id={d.get('id')}")
    return ok(msg='删除成功')
