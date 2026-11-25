# -*- coding: utf-8 -*-
"""通用工具：时间格式化、统一响应、JWT、权限装饰器。"""
import datetime
import functools
import jwt
from flask import jsonify, request, g
import config


# ===== 全局时间格式化函数 =====
def format_time(value, fmt='%Y-%m-%d %H:%M:%S'):
    """统一时间格式化：将 datetime / date / 字符串格式化为指定字符串。
    None 返回空串。"""
    if value is None:
        return ''
    if isinstance(value, datetime.datetime):
        return value.strftime(fmt)
    if isinstance(value, datetime.date):
        return value.strftime('%Y-%m-%d')
    return str(value)


def normalize_row(row):
    """将一行 dict 中的 datetime 字段全部格式化为字符串。"""
    if not row:
        return row
    out = {}
    for k, v in row.items():
        if isinstance(v, (datetime.datetime, datetime.date)):
            out[k] = format_time(v)
        else:
            out[k] = v
    return out


def normalize_rows(rows):
    """批量格式化。"""
    return [normalize_row(r) for r in rows]


# ===== 统一响应 =====
def ok(data=None, msg='success'):
    return jsonify({'code': 0, 'msg': msg, 'data': data})


def fail(msg='error', code=1, data=None):
    return jsonify({'code': code, 'msg': msg, 'data': data})


# ===== JWT =====
def make_token(user_id, username, role_code):
    payload = {
        'uid': user_id,
        'username': username,
        'role': role_code,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=config.JWT_EXPIRE_HOURS),
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)


def parse_token(token):
    try:
        return jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
    except Exception:
        return None


def login_required(func):
    """登录校验装饰器：从 Header Authorization 取 token，挂载到 g.user。"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        token = auth.replace('Bearer ', '').strip() if auth else ''
        if not token:
            token = request.headers.get('token', '')
        payload = parse_token(token)
        if not payload:
            return fail('未登录或登录已过期', code=401)
        g.user = payload
        return func(*args, **kwargs)
    return wrapper


def admin_required(func):
    """超管才允许访问。"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        token = auth.replace('Bearer ', '').strip() if auth else ''
        payload = parse_token(token)
        if not payload:
            return fail('未登录', code=401)
        if payload.get('role') != 'admin':
            return fail('无权限访问', code=403)
        g.user = payload
        return func(*args, **kwargs)
    return wrapper


# ===== 分页参数解析 =====
def get_page_args():
    page = max(1, int(request.args.get('page', 1)))
    page_size = min(100, max(1, int(request.args.get('pageSize', 10))))
    return page, page_size


def paginate(sql_count, sql_list, args=()):
    """通用分页：返回 {list,total,page,pageSize}"""
    from db import query_all, query_one
    page, page_size = get_page_args()
    total = query_one(sql_count, args)['cnt']
    offset = (page - 1) * page_size
    rows = query_all(sql_list + ' LIMIT %s OFFSET %s', tuple(list(args) + [page_size, offset]))
    return {
        'list': normalize_rows(rows),
        'total': total,
        'page': page,
        'pageSize': page_size,
    }


# ===== 操作日志 =====
def write_log(action):
    try:
        from db import execute
        user = getattr(g, 'user', {}) or {}
        execute(
            'INSERT INTO op_log(user_id,username,action,ip,created_at) VALUES(%s,%s,%s,%s,NOW())',
            (user.get('uid', 0), user.get('username', ''), action, request.remote_addr or ''),
        )
    except Exception:
        pass
