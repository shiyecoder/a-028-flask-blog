# -*- coding: utf-8 -*-
"""认证模块：注册、登录、当前用户信息、菜单。"""
from flask import Blueprint, request, g
import bcrypt
from db import query_one, query_all, execute
from utils import ok, fail, make_token, login_required, normalize_row, write_log

bp = Blueprint('auth', __name__, url_prefix='/api')


@bp.route('/register', methods=['POST'])
def register():
    """普通用户注册（角色固定为 user，role_id=3）。"""
    data = request.get_json(force=True, silent=True) or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()
    nickname = (data.get('nickname') or username).strip()
    email = (data.get('email') or '').strip()
    if not username or not password:
        return fail('账号和密码不能为空')
    if len(password) < 6:
        return fail('密码至少 6 位')
    if query_one('SELECT id FROM user WHERE username=%s', (username,)):
        return fail('账号已存在')
    pwd_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    execute(
        'INSERT INTO user(username,password,nickname,email,role_id,status,created_at) '
        'VALUES(%s,%s,%s,%s,3,1,NOW())',
        (username, pwd_hash, nickname, email),
    )
    return ok(msg='注册成功')


@bp.route('/login', methods=['POST'])
def login():
    """登录：返回 token 与用户信息（含角色）。"""
    data = request.get_json(force=True, silent=True) or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()
    if not username or not password:
        return fail('请输入账号和密码')
    row = query_one(
        'SELECT u.*, r.code AS role_code, r.name AS role_name '
        'FROM user u LEFT JOIN role r ON u.role_id=r.id WHERE u.username=%s',
        (username,),
    )
    if not row:
        return fail('账号不存在')
    if row['status'] == 0:
        return fail('账号已被禁用')
    try:
        valid = bcrypt.checkpw(password.encode('utf-8'), row['password'].encode('utf-8'))
    except Exception:
        valid = False
    if not valid:
        return fail('密码错误')
    token = make_token(row['id'], row['username'], row['role_code'])
    user_info = {
        'id': row['id'],
        'username': row['username'],
        'nickname': row['nickname'],
        'avatar': row['avatar'],
        'email': row['email'],
        'role': row['role_code'],
        'roleName': row['role_name'],
    }
    # 写日志
    g.user = {'uid': row['id'], 'username': row['username']}
    write_log('登录系统')
    return ok({'token': token, 'user': user_info})


@bp.route('/me', methods=['GET'])
@login_required
def me():
    uid = g.user['uid']
    row = query_one(
        'SELECT u.id,u.username,u.nickname,u.email,u.avatar,u.intro,u.role_id,r.code AS role_code,r.name AS role_name,u.created_at '
        'FROM user u LEFT JOIN role r ON u.role_id=r.id WHERE u.id=%s', (uid,))
    if not row:
        return fail('用户不存在', code=404)
    return ok(normalize_row(row))


@bp.route('/menus', methods=['GET'])
@login_required
def my_menus():
    """根据当前角色动态返回菜单树（hidden 仍返回，前端按需过滤；分配菜单的接口使用专门接口）。"""
    role_id = query_one('SELECT role_id FROM user WHERE id=%s', (g.user['uid'],))['role_id']
    rows = query_all(
        'SELECT m.* FROM menu m JOIN role_menu rm ON m.id=rm.menu_id '
        'WHERE rm.role_id=%s AND m.hidden=0 ORDER BY m.sort ASC', (role_id,))
    rows = [dict(r) for r in rows]
    # 构建树
    id_map = {r['id']: r for r in rows}
    for r in rows:
        r['children'] = []
        # 时间转字符串
        if r.get('created_at'):
            r['created_at'] = r['created_at'].strftime('%Y-%m-%d %H:%M:%S')
    tree = []
    for r in rows:
        pid = r['parent_id']
        if pid and pid in id_map:
            id_map[pid]['children'].append(r)
        else:
            tree.append(r)
    return ok(tree)
