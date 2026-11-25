# -*- coding: utf-8 -*-
"""文章管理：CRUD、发布、推荐、点赞、收藏、列表搜索分页。"""
from flask import Blueprint, request, g
from db import query_all, query_one, execute
from utils import ok, fail, login_required, paginate, normalize_row, normalize_rows, write_log

bp = Blueprint('article', __name__, url_prefix='/api/article')


@bp.route('/list', methods=['GET'])
def list_article():
    """通用列表（前后台共用）。
    参数：keyword 标题模糊；categoryId；tagId；status（默认 1 已发布；传 -1 表示全部）；
    authorId（个人中心用）；recommend；分页 page/pageSize。"""
    keyword = request.args.get('keyword', '').strip()
    category_id = request.args.get('categoryId', '').strip()
    tag_id = request.args.get('tagId', '').strip()
    status = request.args.get('status', '1').strip()
    author_id = request.args.get('authorId', '').strip()
    recommend = request.args.get('recommend', '').strip()

    where = ' WHERE 1=1'
    args = []
    join_tag = ''
    if keyword:
        where += ' AND a.title LIKE %s'
        args.append(f'%{keyword}%')
    if category_id:
        where += ' AND a.category_id=%s'
        args.append(category_id)
    if tag_id:
        join_tag = ' JOIN article_tag at2 ON a.id=at2.article_id'
        where += ' AND at2.tag_id=%s'
        args.append(tag_id)
    if status != '-1':
        where += ' AND a.status=%s'
        args.append(status)
    if author_id:
        where += ' AND a.author_id=%s'
        args.append(author_id)
    if recommend == '1':
        where += ' AND a.is_recommend=1'

    sql_count = f'SELECT COUNT(DISTINCT a.id) AS cnt FROM article a{join_tag}{where}'
    sql_list = (
        'SELECT a.id,a.title,a.cover,a.summary,a.category_id,c.name AS category_name,'
        'a.author_id,u.nickname AS author_name,u.avatar AS author_avatar,'
        'a.view_count,a.like_count,a.comment_count,a.status,a.is_recommend,a.created_at '
        f'FROM article a{join_tag} '
        'LEFT JOIN category c ON a.category_id=c.id '
        'LEFT JOIN user u ON a.author_id=u.id'
        + where + ' GROUP BY a.id ORDER BY a.created_at DESC')
    data = paginate(sql_count, sql_list, tuple(args))
    # 附加标签
    ids = [r['id'] for r in data['list']]
    if ids:
        in_clause = ','.join(['%s'] * len(ids))
        tag_rows = query_all(
            f'SELECT at1.article_id, t.id, t.name FROM article_tag at1 JOIN tag t ON at1.tag_id=t.id WHERE at1.article_id IN ({in_clause})',
            tuple(ids))
        tag_map = {}
        for tr in tag_rows:
            tag_map.setdefault(tr['article_id'], []).append({'id': tr['id'], 'name': tr['name']})
        for r in data['list']:
            r['tags'] = tag_map.get(r['id'], [])
    return ok(data)


@bp.route('/detail', methods=['GET'])
def detail():
    aid = request.args.get('id', type=int)
    row = query_one(
        'SELECT a.*, c.name AS category_name, u.nickname AS author_name, u.avatar AS author_avatar '
        'FROM article a LEFT JOIN category c ON a.category_id=c.id '
        'LEFT JOIN user u ON a.author_id=u.id WHERE a.id=%s', (aid,))
    if not row:
        return fail('文章不存在', code=404)
    # 浏览数 +1
    execute('UPDATE article SET view_count=view_count+1 WHERE id=%s', (aid,))
    row['view_count'] += 1
    tags = query_all('SELECT t.id,t.name FROM article_tag at1 JOIN tag t ON at1.tag_id=t.id WHERE at1.article_id=%s', (aid,))
    row = normalize_row(row)
    row['tags'] = tags
    return ok(row)


@bp.route('/save', methods=['POST'])
@login_required
def save():
    """新增或编辑文章。普通用户也可发布自己的文章；编辑/超管可编辑任意文章。"""
    d = request.get_json(force=True) or {}
    aid = d.get('id')
    role = g.user.get('role')
    uid = g.user['uid']
    title = (d.get('title') or '').strip()
    if not title:
        return fail('请输入标题')
    cover = d.get('cover') or '/uploads/default_cover.png'
    summary = d.get('summary') or ''
    content = d.get('content') or ''
    category_id = d.get('categoryId')
    if not category_id:
        return fail('请选择分类')
    status = int(d.get('status', 1))
    is_recommend = int(d.get('isRecommend', 0)) if role == 'admin' else 0
    tag_ids = d.get('tagIds') or []

    if aid:
        # 权限校验
        old = query_one('SELECT author_id FROM article WHERE id=%s', (aid,))
        if not old:
            return fail('文章不存在')
        if role not in ('admin', 'editor') and old['author_id'] != uid:
            return fail('无权修改此文章', code=403)
        execute(
            'UPDATE article SET title=%s,cover=%s,summary=%s,content=%s,category_id=%s,'
            'status=%s,is_recommend=%s,updated_at=NOW() WHERE id=%s',
            (title, cover, summary, content, category_id, status, is_recommend, aid))
        execute('DELETE FROM article_tag WHERE article_id=%s', (aid,))
        for tid in tag_ids:
            execute('INSERT INTO article_tag(article_id,tag_id) VALUES(%s,%s)', (aid, tid))
        write_log(f'编辑文章: {title}')
        return ok({'id': aid}, '编辑成功')
    else:
        _, new_id = execute(
            'INSERT INTO article(title,cover,summary,content,category_id,author_id,status,is_recommend,created_at,updated_at) '
            'VALUES(%s,%s,%s,%s,%s,%s,%s,%s,NOW(),NOW())',
            (title, cover, summary, content, category_id, uid, status, is_recommend))
        for tid in tag_ids:
            execute('INSERT INTO article_tag(article_id,tag_id) VALUES(%s,%s)', (new_id, tid))
        write_log(f'发布文章: {title}')
        return ok({'id': new_id}, '发布成功')


@bp.route('/delete', methods=['POST'])
@login_required
def delete():
    d = request.get_json(force=True) or {}
    aid = d.get('id')
    role = g.user.get('role')
    uid = g.user['uid']
    old = query_one('SELECT author_id,title FROM article WHERE id=%s', (aid,))
    if not old:
        return fail('文章不存在')
    if role not in ('admin', 'editor') and old['author_id'] != uid:
        return fail('无权删除', code=403)
    execute('DELETE FROM article WHERE id=%s', (aid,))
    execute('DELETE FROM article_tag WHERE article_id=%s', (aid,))
    execute('DELETE FROM comment WHERE article_id=%s', (aid,))
    execute('DELETE FROM favorite WHERE article_id=%s', (aid,))
    execute('DELETE FROM like_log WHERE article_id=%s', (aid,))
    write_log(f'删除文章: {old["title"]}')
    return ok(msg='删除成功')


@bp.route('/toggle-recommend', methods=['POST'])
@login_required
def toggle_recommend():
    if g.user.get('role') != 'admin':
        return fail('无权限', code=403)
    d = request.get_json(force=True) or {}
    execute('UPDATE article SET is_recommend=1-is_recommend WHERE id=%s', (d.get('id'),))
    return ok(msg='操作成功')


@bp.route('/like', methods=['POST'])
@login_required
def like():
    d = request.get_json(force=True) or {}
    aid = d.get('id')
    uid = g.user['uid']
    exist = query_one('SELECT id FROM like_log WHERE user_id=%s AND article_id=%s', (uid, aid))
    if exist:
        execute('DELETE FROM like_log WHERE id=%s', (exist['id'],))
        execute('UPDATE article SET like_count=GREATEST(like_count-1,0) WHERE id=%s', (aid,))
        return ok({'liked': False}, '已取消点赞')
    execute('INSERT INTO like_log(user_id,article_id,created_at) VALUES(%s,%s,NOW())', (uid, aid))
    execute('UPDATE article SET like_count=like_count+1 WHERE id=%s', (aid,))
    return ok({'liked': True}, '点赞成功')


@bp.route('/favorite', methods=['POST'])
@login_required
def favorite():
    d = request.get_json(force=True) or {}
    aid = d.get('id')
    uid = g.user['uid']
    exist = query_one('SELECT id FROM favorite WHERE user_id=%s AND article_id=%s', (uid, aid))
    if exist:
        execute('DELETE FROM favorite WHERE id=%s', (exist['id'],))
        return ok({'favorited': False}, '已取消收藏')
    execute('INSERT INTO favorite(user_id,article_id,created_at) VALUES(%s,%s,NOW())', (uid, aid))
    return ok({'favorited': True}, '收藏成功')


@bp.route('/like-status', methods=['GET'])
@login_required
def like_status():
    """返回当前用户对文章的点赞 / 收藏状态。"""
    aid = request.args.get('id', type=int)
    uid = g.user['uid']
    liked = query_one('SELECT 1 FROM like_log WHERE user_id=%s AND article_id=%s', (uid, aid)) is not None
    fav = query_one('SELECT 1 FROM favorite WHERE user_id=%s AND article_id=%s', (uid, aid)) is not None
    return ok({'liked': liked, 'favorited': fav})


@bp.route('/my-favorites', methods=['GET'])
@login_required
def my_favorites():
    uid = g.user['uid']
    sql_count = 'SELECT COUNT(*) AS cnt FROM favorite WHERE user_id=%s'
    sql_list = (
        'SELECT a.id,a.title,a.cover,a.summary,c.name AS category_name,'
        'u.nickname AS author_name,a.created_at,f.created_at AS fav_time '
        'FROM favorite f JOIN article a ON f.article_id=a.id '
        'LEFT JOIN category c ON a.category_id=c.id '
        'LEFT JOIN user u ON a.author_id=u.id '
        'WHERE f.user_id=%s ORDER BY f.created_at DESC')
    return ok(paginate(sql_count, sql_list, (uid,)))
