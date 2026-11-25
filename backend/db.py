# -*- coding: utf-8 -*-
"""数据库连接工具：基于 PyMySQL，提供获取连接 / 通用查询封装。"""
import pymysql
from pymysql.cursors import DictCursor
import config


def get_conn():
    """获取一个 MySQL 连接（短连接，调用方负责关闭）。"""
    return pymysql.connect(
        host=config.MYSQL_HOST,
        port=config.MYSQL_PORT,
        user=config.MYSQL_USER,
        password=config.MYSQL_PASSWORD,
        database=config.MYSQL_DB,
        charset=config.MYSQL_CHARSET,
        cursorclass=DictCursor,
        autocommit=False,
    )


def query_all(sql, args=None):
    """查询多行。"""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args or ())
            return cur.fetchall()
    finally:
        conn.close()


def query_one(sql, args=None):
    """查询单行。"""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args or ())
            return cur.fetchone()
    finally:
        conn.close()


def execute(sql, args=None):
    """执行 update/insert/delete，返回受影响行数。"""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            rows = cur.execute(sql, args or ())
            conn.commit()
            return rows, cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
