# -*- coding: utf-8 -*-
"""MySQL 操作封装：测试造数、落库校验、数据清理统一入口"""
import pymysql

from utils.logger import logger


class DBClient:
    def __init__(self, **config):
        self.config = config
        self.conn = None

    def connect(self):
        if self.conn is None or not self.conn.open:
            self.conn = pymysql.connect(cursorclass=pymysql.cursors.DictCursor, **self.config)
            logger.info(f"[DB] 已连接 {self.config['host']}:{self.config['port']}/{self.config['database']}")
        return self.conn

    def close(self):
        if self.conn and self.conn.open:
            self.conn.close()
            self.conn = None
            logger.info("[DB] 连接已关闭")

    def query(self, sql, params=None):
        """查询多行，返回 list[dict]"""
        logger.debug(f"[DB] Query: {sql} | params={params}")
        with self.connect().cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()

    def query_one(self, sql, params=None):
        """查询单行，返回 dict 或 None"""
        rows = self.query(sql, params)
        return rows[0] if rows else None

    def execute(self, sql, params=None):
        """执行写操作并提交，返回影响行数"""
        logger.info(f"[DB] Execute: {sql} | params={params}")
        conn = self.connect()
        with conn.cursor() as cursor:
            affected = cursor.execute(sql, params or ())
            conn.commit()
            return affected

    def execute_many(self, sql, params_list):
        """批量写入并提交，返回影响行数"""
        logger.info(f"[DB] ExecuteMany: {sql} | {len(params_list)} 组参数")
        conn = self.connect()
        with conn.cursor() as cursor:
            affected = cursor.executemany(sql, params_list)
            conn.commit()
            return affected
