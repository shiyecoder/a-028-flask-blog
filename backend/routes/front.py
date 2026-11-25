# -*- coding: utf-8 -*-
"""前台聚合接口：首页数据。"""
from flask import Blueprint
from db import query_all
from utils import ok, normalize_rows

bp = Blueprint('front', __name__, url_prefix='/api/front')


@bp.route('/home', methods=['GET'])
def home():
    """首页：轮播 + 推荐 + 最新 + 热门标签 + 公告。"""
    banners = query_all('SELECT id,title,image,link FROM banner WHERE status=1 ORDER BY sort ASC')
    recommend = query_all(
        'SELECT a.id,a.title,a.cover,a.summary,a.view_count,a.like_count,a.comment_count,a.created_at,'
        'c.name AS category_name,u.nickname AS author_name '
        'FROM article a LEFT JOIN category c ON a.category_id=c.id '
        'LEFT JOIN user u ON a.author_id=u.id '
        'WHERE a.status=1 AND a.is_recommend=1 ORDER BY a.created_at DESC LIMIT 6')
    latest = query_all(
        'SELECT a.id,a.title,a.cover,a.summary,a.view_count,a.comment_count,a.created_at,'
        'c.name AS category_name,u.nickname AS author_name '
        'FROM article a LEFT JOIN category c ON a.category_id=c.id '
        'LEFT JOIN user u ON a.author_id=u.id '
        'WHERE a.status=1 ORDER BY a.created_at DESC LIMIT 8')
    hot_tags = query_all(
        'SELECT t.id,t.name, COUNT(at1.article_id) AS cnt FROM tag t '
        'LEFT JOIN article_tag at1 ON at1.tag_id=t.id GROUP BY t.id ORDER BY cnt DESC LIMIT 12')
    notices = query_all('SELECT id,title,created_at FROM notice ORDER BY created_at DESC LIMIT 5')
    return ok({
        'banners': normalize_rows(banners),
        'recommend': normalize_rows(recommend),
        'latest': normalize_rows(latest),
        'hotTags': hot_tags,
        'notices': normalize_rows(notices),
    })
