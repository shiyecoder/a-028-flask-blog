# -*- coding: utf-8 -*-
"""公告 / 轮播图 管理与查询。"""
from flask import Blueprint, request
from db import query_all, query_one, execute
from utils import ok, fail, admin_required, paginate, normalize_row, normalize_rows, write_log

bp = Blueprint('notice', __name__, url_prefix='/api/notice')


@bp.route('/list', methods=['GET'])
def list_notice():
    keyword = request.args.get('keyword', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND title LIKE %s'
        args.append(f'%{keyword}%')
    sql_count = 'SELECT COUNT(*) AS cnt FROM notice' + where
    sql_list = 'SELECT * FROM notice' + where + ' ORDER BY created_at DESC'
    return ok(paginate(sql_count, sql_list, tuple(args)))


@bp.route('/detail', methods=['GET'])
def detail_notice():
    nid = request.args.get('id', type=int)
    row = query_one('SELECT * FROM notice WHERE id=%s', (nid,))
    return ok(normalize_row(row))


@bp.route('/save', methods=['POST'])
@admin_required
def save_notice():
    d = request.get_json(force=True) or {}
    if d.get('id'):
        execute('UPDATE notice SET title=%s,cover=%s,content=%s WHERE id=%s',
                (d.get('title'), d.get('cover', ''), d.get('content', ''), d.get('id')))
    else:
        execute('INSERT INTO notice(title,cover,content,created_at) VALUES(%s,%s,%s,NOW())',
                (d.get('title'), d.get('cover', ''), d.get('content', '')))
    return ok(msg='保存成功')


@bp.route('/delete', methods=['POST'])
@admin_required
def delete_notice():
    d = request.get_json(force=True) or {}
    execute('DELETE FROM notice WHERE id=%s', (d.get('id'),))
    return ok(msg='删除成功')


# ====== 轮播图 ======
bp_banner = Blueprint('banner', __name__, url_prefix='/api/banner')


@bp_banner.route('/list', methods=['GET'])
def list_banner():
    sql_count = 'SELECT COUNT(*) AS cnt FROM banner'
    sql_list = 'SELECT * FROM banner ORDER BY sort ASC, id ASC'
    return ok(paginate(sql_count, sql_list, ()))


@bp_banner.route('/active', methods=['GET'])
def active_banner():
    rows = query_all('SELECT * FROM banner WHERE status=1 ORDER BY sort ASC')
    return ok(normalize_rows(rows))


@bp_banner.route('/save', methods=['POST'])
@admin_required
def save_banner():
    d = request.get_json(force=True) or {}
    if d.get('id'):
        execute('UPDATE banner SET title=%s,image=%s,link=%s,sort=%s,status=%s WHERE id=%s',
                (d.get('title'), d.get('image'), d.get('link', ''), d.get('sort', 0), d.get('status', 1), d.get('id')))
    else:
        execute('INSERT INTO banner(title,image,link,sort,status,created_at) VALUES(%s,%s,%s,%s,%s,NOW())',
                (d.get('title'), d.get('image'), d.get('link', ''), d.get('sort', 0), d.get('status', 1)))
    return ok(msg='保存成功')


@bp_banner.route('/delete', methods=['POST'])
@admin_required
def delete_banner():
    d = request.get_json(force=True) or {}
    execute('DELETE FROM banner WHERE id=%s', (d.get('id'),))
    return ok(msg='删除成功')
