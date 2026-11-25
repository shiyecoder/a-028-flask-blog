# -*- coding: utf-8 -*-
"""角色管理：列表 / 增删改 / 分配菜单。"""
from flask import Blueprint, request
from db import query_all, query_one, execute
from utils import ok, fail, admin_required, normalize_rows, write_log

bp = Blueprint('role', __name__, url_prefix='/api/role')


@bp.route('/list', methods=['GET'])
@admin_required
def list_role():
    rows = query_all('SELECT * FROM role ORDER BY id ASC')
    return ok(normalize_rows(rows))


@bp.route('/all', methods=['GET'])
def all_role():
    """下拉用，无权限要求。"""
    rows = query_all('SELECT id,name,code FROM role ORDER BY id ASC')
    return ok(rows)


@bp.route('/add', methods=['POST'])
@admin_required
def add_role():
    d = request.get_json(force=True) or {}
    if query_one('SELECT id FROM role WHERE code=%s', (d.get('code'),)):
        return fail('角色编码已存在')
    execute('INSERT INTO role(name,code,description,created_at) VALUES(%s,%s,%s,NOW())',
            (d.get('name'), d.get('code'), d.get('description', '')))
    write_log(f"新增角色: {d.get('name')}")
    return ok(msg='新增成功')


@bp.route('/update', methods=['POST'])
@admin_required
def update_role():
    d = request.get_json(force=True) or {}
    execute('UPDATE role SET name=%s,description=%s WHERE id=%s',
            (d.get('name'), d.get('description', ''), d.get('id')))
    write_log(f"修改角色: {d.get('name')}")
    return ok(msg='修改成功')


@bp.route('/delete', methods=['POST'])
@admin_required
def delete_role():
    d = request.get_json(force=True) or {}
    rid = d.get('id')
    if rid in (1, 2, 3):
        return fail('系统内置角色不可删除')
    if query_one('SELECT id FROM user WHERE role_id=%s', (rid,)):
        return fail('该角色下还有用户，无法删除')
    execute('DELETE FROM role WHERE id=%s', (rid,))
    execute('DELETE FROM role_menu WHERE role_id=%s', (rid,))
    write_log(f"删除角色: id={rid}")
    return ok(msg='删除成功')


@bp.route('/menus', methods=['GET'])
@admin_required
def role_menus():
    """获取该角色已分配的菜单 id 列表。"""
    rid = request.args.get('roleId', type=int)
    rows = query_all('SELECT menu_id FROM role_menu WHERE role_id=%s', (rid,))
    return ok([r['menu_id'] for r in rows])


@bp.route('/assign', methods=['POST'])
@admin_required
def assign_menus():
    """为角色分配菜单（覆盖式）。注意：hidden=1 的菜单（菜单管理）禁止通过该接口操作，
    若是 admin 角色则保留它原本的关联。"""
    d = request.get_json(force=True) or {}
    rid = d.get('roleId')
    menu_ids = d.get('menuIds') or []
    if not rid:
        return fail('参数缺失')
    # 取出 hidden=1 的菜单 id
    hidden_ids = [r['id'] for r in query_all('SELECT id FROM menu WHERE hidden=1')]
    # 当前角色已有的 hidden 菜单关联保留
    keep_hidden = [r['menu_id'] for r in query_all(
        'SELECT menu_id FROM role_menu WHERE role_id=%s AND menu_id IN (%s)' % (
            '%s', ','.join(['%s'] * len(hidden_ids)) if hidden_ids else 'NULL'),
        tuple([rid] + hidden_ids) if hidden_ids else (rid,))]
    final_ids = list(set([int(x) for x in menu_ids] + keep_hidden))
    execute('DELETE FROM role_menu WHERE role_id=%s', (rid,))
    for mid in final_ids:
        execute('INSERT INTO role_menu(role_id,menu_id) VALUES(%s,%s)', (rid, mid))
    write_log(f"为角色 id={rid} 分配菜单 共{len(final_ids)}个")
    return ok(msg='分配成功')
