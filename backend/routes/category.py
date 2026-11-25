# -*- coding: utf-8 -*-
"""分类、标签管理。"""
from flask import Blueprint, request
from db import query_all, query_one, execute
from utils import ok, fail, admin_required, paginate, normalize_rows, write_log

bp = Blueprint('category', __name__, url_prefix='/api/category')


@bp.route('/list', methods=['GET'])
def list_cate():
    keyword = request.args.get('keyword', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND name LIKE %s'
        args.append(f'%{keyword}%')
    sql_count = 'SELECT COUNT(*) AS cnt FROM category' + where
    sql_list = ('SELECT c.*, (SELECT COUNT(*) FROM article a WHERE a.category_id=c.id) AS article_count '
                'FROM category c' + where + ' ORDER BY sort ASC, id ASC')
    return ok(paginate(sql_count, sql_list, tuple(args)))


@bp.route('/all', methods=['GET'])
def all_cate():
    rows = query_all('SELECT id,name FROM category ORDER BY sort ASC')
    return ok(rows)


@bp.route('/save', methods=['POST'])
@admin_required
def save_cate():
    d = request.get_json(force=True) or {}
    if d.get('id'):
        execute('UPDATE category SET name=%s,description=%s,sort=%s WHERE id=%s',
                (d.get('name'), d.get('description', ''), d.get('sort', 0), d.get('id')))
        write_log(f"修改分类: {d.get('name')}")
    else:
        if query_one('SELECT id FROM category WHERE name=%s', (d.get('name'),)):
            return fail('分类名已存在')
        execute('INSERT INTO category(name,description,sort,created_at) VALUES(%s,%s,%s,NOW())',
                (d.get('name'), d.get('description', ''), d.get('sort', 0)))
        write_log(f"新增分类: {d.get('name')}")
    return ok(msg='保存成功')


@bp.route('/delete', methods=['POST'])
@admin_required
def delete_cate():
    d = request.get_json(force=True) or {}
    if query_one('SELECT id FROM article WHERE category_id=%s', (d.get('id'),)):
        return fail('该分类下有文章，无法删除')
    execute('DELETE FROM category WHERE id=%s', (d.get('id'),))
    return ok(msg='删除成功')


# ===================== 标签 =====================
bp_tag = Blueprint('tag', __name__, url_prefix='/api/tag')


@bp_tag.route('/list', methods=['GET'])
def list_tag():
    keyword = request.args.get('keyword', '').strip()
    where = ' WHERE 1=1'
    args = []
    if keyword:
        where += ' AND name LIKE %s'
        args.append(f'%{keyword}%')
    sql_count = 'SELECT COUNT(*) AS cnt FROM tag' + where
    sql_list = ('SELECT t.*, (SELECT COUNT(*) FROM article_tag at1 WHERE at1.tag_id=t.id) AS article_count '
                'FROM tag t' + where + ' ORDER BY id ASC')
    return ok(paginate(sql_count, sql_list, tuple(args)))


@bp_tag.route('/all', methods=['GET'])
def all_tag():
    rows = query_all('SELECT id,name FROM tag ORDER BY id ASC')
    return ok(rows)


@bp_tag.route('/save', methods=['POST'])
@admin_required
def save_tag():
    d = request.get_json(force=True) or {}
    if d.get('id'):
        execute('UPDATE tag SET name=%s WHERE id=%s', (d.get('name'), d.get('id')))
    else:
        if query_one('SELECT id FROM tag WHERE name=%s', (d.get('name'),)):
            return fail('标签已存在')
        execute('INSERT INTO tag(name,created_at) VALUES(%s,NOW())', (d.get('name'),))
    return ok(msg='保存成功')


@bp_tag.route('/delete', methods=['POST'])
@admin_required
def delete_tag():
    d = request.get_json(force=True) or {}
    execute('DELETE FROM article_tag WHERE tag_id=%s', (d.get('id'),))
    execute('DELETE FROM tag WHERE id=%s', (d.get('id'),))
    return ok(msg='删除成功')
