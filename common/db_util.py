"""
文件作用：
封装数据库连接、查询和初始化。

项目默认使用 SQLite，方便本地快速运行；
同时保留 PostgreSQL 连接方式，方便简历和面试中说明正式项目如何接入 PostgreSQL。
"""

import os
import sqlite3
from typing import Any, Dict, List, Optional

from common.log_util import get_logger
from common.yaml_util import get_project_root, read_yaml

logger = get_logger(__name__)

try:
    import psycopg2
    import psycopg2.extras
except ImportError:
    # SQLite 快速演示不需要 psycopg2。
    # 只有当 db_type=postgresql 时才必须安装 PostgreSQL 驱动。
    psycopg2 = None


class DBUtil:
    """
    作用：数据库工具类。
    输入：
        db_type：sqlite 或 postgresql；不传时读取 config/db.yaml 的 default。
    输出：
        提供 query_one、query_all、execute 等方法。
    """

    def __init__(self, db_type: Optional[str] = None):
        self.config = read_yaml("config/db.yaml")
        self.db_type = db_type or self.config.get("default", "sqlite")

    def get_connection(self):
        """
        作用：根据配置获取数据库连接。
        输入：无。
        输出：SQLite 或 PostgreSQL 连接对象。
        """
        if self.db_type == "postgresql":
            if psycopg2 is None:
                raise RuntimeError(
                    "当前未安装 psycopg2-binary，无法连接 PostgreSQL。"
                    "请执行：pip install psycopg2-binary==2.9.9"
                )

            pg = self.config["postgresql"]
            return psycopg2.connect(
                host=pg["host"],
                port=pg["port"],
                database=pg["database"],
                user=pg["user"],
                password=pg["password"],
                cursor_factory=psycopg2.extras.RealDictCursor,
            )

        sqlite_conf = self.config["sqlite"]
        db_path = sqlite_conf["db_path"]
        if not os.path.isabs(db_path):
            db_path = os.path.join(get_project_root(), db_path)

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_sqlite_db(self) -> None:
        """
        作用：初始化 SQLite 数据库，适合本地快速演示。
        输入：无。
        输出：无。
        """
        sql_path = os.path.join(get_project_root(), "sql", "init_sqlite.sql")
        with open(sql_path, "r", encoding="utf-8") as file:
            init_sql = file.read()

        conn = self.get_connection()
        try:
            conn.executescript(init_sql)
            conn.commit()
            logger.info("SQLite 数据库初始化完成")
        finally:
            conn.close()

    def query_one(self, sql: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        """
        作用：查询单条数据。
        输入：
            sql：SQL 语句。
            params：SQL 参数，避免字符串拼接造成 SQL 注入风险。
        输出：
            查询到返回 dict，查询不到返回 None。
        """
        logger.info("执行查询 SQL: %s, 参数: %s", sql, params)
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def query_all(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        作用：查询多条数据。
        输入：
            sql：SQL 语句。
            params：SQL 参数。
        输出：
            list[dict]：查询结果列表。
        """
        logger.info("执行查询 SQL: %s, 参数: %s", sql, params)
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def execute(self, sql: str, params: tuple = ()) -> int:
        """
        作用：执行新增、修改、删除 SQL。
        输入：
            sql：SQL 语句。
            params：SQL 参数。
        输出：
            受影响行数。
        """
        logger.info("执行变更 SQL: %s, 参数: %s", sql, params)
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount
        except Exception:
            conn.rollback()
            logger.exception("数据库执行异常")
            raise
        finally:
            conn.close()
