# -*- coding: utf-8 -*-
"""评论：列表、新增、删除、回复（楼中楼）。"""
from flask import Blueprint, request, g
from db import query_all, query_one, execute
from utils import ok, fail, login_required, paginate, normalize_rows, write_log

bp = Blueprint('comment', __name__, url_prefix='/api/comment')


@bp.route('/list', methods=['GET'])
def list_comment():
    """后台管理列表：可按文章 / 用户搜索。"""
    keyword = request.args.get('keyword', '').strip()
    article_id = request.args.get('articleId', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND (c.content LIKE %s OR u.username LIKE %s OR a.title LIKE %s)'
        like = f'%{keyword}%'
        args += [like, like, like]
    if article_id:
        where += ' AND c.article_id=%s'
        args.append(article_id)
    sql_count = 'SELECT COUNT(*) AS cnt FROM comment c LEFT JOIN user u ON c.user_id=u.id LEFT JOIN article a ON c.article_id=a.id' + where
    sql_list = (
        'SELECT c.id,c.article_id,a.title AS article_title,c.user_id,u.nickname AS user_name,'
        'u.avatar AS user_avatar,c.parent_id,c.content,c.created_at '
        'FROM comment c LEFT JOIN user u ON c.user_id=u.id '
        'LEFT JOIN article a ON c.article_id=a.id'
        + where + ' ORDER BY c.created_at DESC')
    return ok(paginate(sql_count, sql_list, tuple(args)))


@bp.route('/by-article', methods=['GET'])
def by_article():
    """前台文章详情页：返回扁平列表（前端构建楼中楼）。"""
    aid = request.args.get('articleId', type=int)
    rows = query_all(
        'SELECT c.id,c.article_id,c.user_id,u.nickname AS user_name,u.avatar AS user_avatar,'
        'c.parent_id,c.content,c.created_at '
        'FROM comment c LEFT JOIN user u ON c.user_id=u.id '
        'WHERE c.article_id=%s ORDER BY c.created_at ASC', (aid,))
    return ok(normalize_rows(rows))


@bp.route('/add', methods=['POST'])
@login_required
def add():
    d = request.get_json(force=True) or {}
    aid = d.get('articleId')
    content = (d.get('content') or '').strip()
    parent_id = d.get('parentId', 0)
    if not aid or not content:
        return fail('参数缺失')
    execute('INSERT INTO comment(article_id,user_id,parent_id,content,created_at) VALUES(%s,%s,%s,%s,NOW())',
            (aid, g.user['uid'], parent_id, content))
    execute('UPDATE article SET comment_count=comment_count+1 WHERE id=%s', (aid,))
    write_log(f'新增评论: 文章id={aid}')
    return ok(msg='评论成功')


@bp.route('/delete', methods=['POST'])
@login_required
def delete():
    d = request.get_json(force=True) or {}
    cid = d.get('id')
    role = g.user.get('role')
    row = query_one('SELECT user_id, article_id FROM comment WHERE id=%s', (cid,))
    if not row:
        return fail('评论不存在')
    if role not in ('admin', 'editor') and row['user_id'] != g.user['uid']:
        return fail('无权删除', code=403)
    execute('DELETE FROM comment WHERE id=%s', (cid,))
    execute('UPDATE article SET comment_count=GREATEST(comment_count-1,0) WHERE id=%s', (row['article_id'],))
    write_log(f'删除评论: id={cid}')
    return ok(msg='删除成功')


@bp.route('/my', methods=['GET'])
@login_required
def my_comments():
    uid = g.user['uid']
    sql_count = 'SELECT COUNT(*) AS cnt FROM comment WHERE user_id=%s'
    sql_list = ('SELECT c.id,c.article_id,a.title AS article_title,c.content,c.created_at '
                'FROM comment c LEFT JOIN article a ON c.article_id=a.id '
                'WHERE c.user_id=%s ORDER BY c.created_at DESC')
    return ok(paginate(sql_count, sql_list, (uid,)))
