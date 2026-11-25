# -*- coding: utf-8 -*-
"""仪表盘统计接口：返回首页所需 5-7 个图表数据 + 顶部数字卡片。"""
from flask import Blueprint
from datetime import datetime, timedelta
from db import query_all, query_one
from utils import ok, admin_required

bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@bp.route('/overview', methods=['GET'])
@admin_required
def overview():
    """统计概览。"""
    # 数字卡片
    user_total = query_one('SELECT COUNT(*) AS cnt FROM user')['cnt']
    article_total = query_one('SELECT COUNT(*) AS cnt FROM article')['cnt']
    comment_total = query_one('SELECT COUNT(*) AS cnt FROM comment')['cnt']
    view_total = query_one('SELECT COALESCE(SUM(view_count),0) AS cnt FROM article')['cnt']

    # 1. 文章发布趋势（以数据中最新一篇的日期为基准往前 30 天，
    #    直接用 today 会在样例数据是往期时整条曲线全是 0）
    latest = query_one('SELECT MAX(created_at) AS m FROM article')['m']
    today = latest.date() if latest else datetime.now().date()
    days = [(today - timedelta(days=29 - i)).strftime('%m-%d') for i in range(30)]
    full_dates = [(today - timedelta(days=29 - i)) for i in range(30)]
    rows = query_all(
        "SELECT DATE_FORMAT(created_at,'%%Y-%%m-%%d') AS d, COUNT(*) AS cnt "
        "FROM article WHERE created_at >= %s GROUP BY d", (full_dates[0],))
    art_map = {r['d']: r['cnt'] for r in rows}
    article_trend = [art_map.get(d.strftime('%Y-%m-%d'), 0) for d in full_dates]

    # 2. 用户注册趋势
    rows = query_all(
        "SELECT DATE_FORMAT(created_at,'%%Y-%%m-%%d') AS d, COUNT(*) AS cnt "
        "FROM user WHERE created_at >= %s GROUP BY d", (full_dates[0],))
    user_map = {r['d']: r['cnt'] for r in rows}
    user_trend = [user_map.get(d.strftime('%Y-%m-%d'), 0) for d in full_dates]

    # 3. 分类文章数量
    cate_rows = query_all(
        'SELECT c.name, COUNT(a.id) AS cnt FROM category c '
        'LEFT JOIN article a ON a.category_id=c.id AND a.status=1 GROUP BY c.id ORDER BY c.sort')

    # 4. 评论数 Top10 文章
    top_rows = query_all(
        'SELECT title, comment_count FROM article WHERE status=1 ORDER BY comment_count DESC LIMIT 10')

    # 5. 标签使用次数（饼图）
    tag_rows = query_all(
        'SELECT t.name, COUNT(at1.article_id) AS cnt FROM tag t '
        'LEFT JOIN article_tag at1 ON at1.tag_id=t.id GROUP BY t.id ORDER BY cnt DESC LIMIT 10')

    # 6. 文章状态分布
    status_rows = query_all(
        "SELECT CASE status WHEN 1 THEN '已发布' ELSE '草稿' END AS name, COUNT(*) AS value FROM article GROUP BY status")

    # 7. 近 7 天浏览量（按文章 view_count 模拟，按近 7 天文章浏览总和近似）
    week_dates = [(today - timedelta(days=6 - i)) for i in range(7)]
    rows = query_all(
        "SELECT DATE_FORMAT(created_at,'%%Y-%%m-%%d') AS d, COALESCE(SUM(view_count),0) AS cnt "
        "FROM article WHERE created_at >= %s GROUP BY d", (week_dates[0],))
    view_map = {r['d']: int(r['cnt']) for r in rows}
    view_trend = {
        'days': [d.strftime('%m-%d') for d in week_dates],
        'values': [view_map.get(d.strftime('%Y-%m-%d'), 0) for d in week_dates],
    }

    return ok({
        'cards': {
            'userTotal': user_total,
            'articleTotal': article_total,
            'commentTotal': comment_total,
            'viewTotal': int(view_total),
        },
        'days': days,
        'articleTrend': article_trend,
        'userTrend': user_trend,
        'category': [{'name': r['name'], 'value': r['cnt']} for r in cate_rows],
        'topComments': [{'name': r['title'][:14], 'value': r['comment_count']} for r in top_rows],
        'tagPie': [{'name': r['name'], 'value': r['cnt']} for r in tag_rows],
        'statusPie': [{'name': r['name'], 'value': r['value']} for r in status_rows],
        'viewTrend': view_trend,
    })
