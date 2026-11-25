# -*- coding: utf-8 -*-
"""菜单管理：树形列表 / 增删改查 / 角色分配菜单（隐藏 hidden=1 的菜单）。"""
from flask import Blueprint, request
from db import query_all, query_one, execute
from utils import ok, fail, admin_required, login_required, write_log

bp = Blueprint('menu', __name__, url_prefix='/api/menu')


def _build_tree(rows):
    id_map = {r['id']: dict(r, children=[]) for r in rows}
    tree = []
    for r in id_map.values():
        if r.get('created_at') and not isinstance(r['created_at'], str):
            r['created_at'] = r['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        pid = r['parent_id']
        if pid and pid in id_map:
            id_map[pid]['children'].append(r)
        else:
            tree.append(r)
    return tree


@bp.route('/tree', methods=['GET'])
@admin_required
def tree():
    """全部菜单树（管理员菜单管理界面用）。"""
    rows = query_all('SELECT * FROM menu ORDER BY sort ASC')
    return ok(_build_tree(rows))


@bp.route('/assign-tree', methods=['GET'])
@login_required
def assign_tree():
    """用于「分配菜单」的树：自动隐藏 hidden=1 的节点。"""
    rows = query_all('SELECT * FROM menu WHERE hidden=0 ORDER BY sort ASC')
    return ok(_build_tree(rows))


@bp.route('/add', methods=['POST'])
@admin_required
def add():
    d = request.get_json(force=True) or {}
    execute(
        'INSERT INTO menu(parent_id,name,path,icon,sort,type,hidden,created_at) '
        'VALUES(%s,%s,%s,%s,%s,%s,%s,NOW())',
        (d.get('parent_id', 0), d.get('name', ''), d.get('path', ''),
         d.get('icon', ''), d.get('sort', 0), d.get('type', 2), d.get('hidden', 0)),
    )
    write_log(f"新增菜单: {d.get('name','')}")
    return ok(msg='新增成功')


@bp.route('/update', methods=['POST'])
@admin_required
def update():
    d = request.get_json(force=True) or {}
    execute(
        'UPDATE menu SET parent_id=%s,name=%s,path=%s,icon=%s,sort=%s,type=%s,hidden=%s WHERE id=%s',
        (d.get('parent_id', 0), d.get('name', ''), d.get('path', ''),
         d.get('icon', ''), d.get('sort', 0), d.get('type', 2), d.get('hidden', 0), d.get('id')),
    )
    write_log(f"修改菜单: {d.get('name','')}")
    return ok(msg='修改成功')


@bp.route('/delete', methods=['POST'])
@admin_required
def delete():
    d = request.get_json(force=True) or {}
    mid = d.get('id')
    if query_one('SELECT id FROM menu WHERE parent_id=%s', (mid,)):
        return fail('请先删除子菜单')
    execute('DELETE FROM menu WHERE id=%s', (mid,))
    execute('DELETE FROM role_menu WHERE menu_id=%s', (mid,))
    write_log(f"删除菜单: id={mid}")
    return ok(msg='删除成功')
