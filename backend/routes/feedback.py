# -*- coding: utf-8 -*-
"""反馈 / 操作日志。"""
from flask import Blueprint, request, g
from db import query_all, query_one, execute
from utils import ok, fail, login_required, admin_required, paginate, write_log

bp = Blueprint('feedback', __name__, url_prefix='/api/feedback')


@bp.route('/list', methods=['GET'])
@admin_required
def list_fb():
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND (f.content LIKE %s OR u.username LIKE %s)'
        like = f'%{keyword}%'
        args += [like, like]
    if status != '':
        where += ' AND f.status=%s'
        args.append(status)
    sql_count = 'SELECT COUNT(*) AS cnt FROM feedback f LEFT JOIN user u ON f.user_id=u.id' + where
    sql_list = (
        'SELECT f.id,f.user_id,u.nickname AS user_name,f.content,f.reply,f.status,f.created_at,f.replied_at '
        'FROM feedback f LEFT JOIN user u ON f.user_id=u.id'
        + where + ' ORDER BY f.created_at DESC')
    return ok(paginate(sql_count, sql_list, tuple(args)))


@bp.route('/my', methods=['GET'])
@login_required
def my_fb():
    uid = g.user['uid']
    sql_count = 'SELECT COUNT(*) AS cnt FROM feedback WHERE user_id=%s'
    sql_list = 'SELECT * FROM feedback WHERE user_id=%s ORDER BY created_at DESC'
    return ok(paginate(sql_count, sql_list, (uid,)))


@bp.route('/submit', methods=['POST'])
@login_required
def submit():
    d = request.get_json(force=True) or {}
    content = (d.get('content') or '').strip()
    if not content:
        return fail('内容不能为空')
    execute('INSERT INTO feedback(user_id,content,status,created_at) VALUES(%s,%s,0,NOW())',
            (g.user['uid'], content))
    write_log('提交反馈')
    return ok(msg='提交成功')


@bp.route('/reply', methods=['POST'])
@admin_required
def reply():
    d = request.get_json(force=True) or {}
    reply = (d.get('reply') or '').strip()
    fid = d.get('id')
    if not reply:
        return fail('回复内容不能为空')
    execute('UPDATE feedback SET reply=%s,status=1,replied_at=NOW() WHERE id=%s', (reply, fid))
    write_log(f'回复反馈: id={fid}')
    return ok(msg='回复成功')


@bp.route('/delete', methods=['POST'])
@admin_required
def delete_fb():
    d = request.get_json(force=True) or {}
    execute('DELETE FROM feedback WHERE id=%s', (d.get('id'),))
    write_log(f"删除反馈: id={d.get('id')}")
    return ok(msg='删除成功')


# ====== 操作日志 ======
bp_log = Blueprint('oplog', __name__, url_prefix='/api/log')


@bp_log.route('/list', methods=['GET'])
@admin_required
def list_log():
    keyword = request.args.get('keyword', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND (action LIKE %s OR username LIKE %s)'
        like = f'%{keyword}%'
        args += [like, like]
    sql_count = 'SELECT COUNT(*) AS cnt FROM op_log' + where
    sql_list = 'SELECT * FROM op_log' + where + ' ORDER BY created_at DESC'
    return ok(paginate(sql_count, sql_list, tuple(args)))
