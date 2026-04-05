import sqlite3
from contextlib import contextmanager
from pathlib import Path


def _sqlite_connection(settings):
    settings.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.sqlite_path)
    conn.row_factory = sqlite3.Row
    return conn


def _mysql_connection(settings):
    try:
        import pymysql
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "当前环境未安装 PyMySQL，无法使用 MySQL 后端。"
        ) from exc

    return pymysql.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_database,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


@contextmanager
def get_connection(settings):
    conn = (
        _mysql_connection(settings)
        if settings.database_backend == "mysql"
        else _sqlite_connection(settings)
    )
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_sql_file(settings, sql_path: Path):
    sql_text = sql_path.read_text(encoding="utf-8")
    with get_connection(settings) as conn:
        if settings.database_backend == "mysql":
            with conn.cursor() as cursor:
                for statement in [segment.strip() for segment in sql_text.split(";")]:
                    if statement:
                        cursor.execute(statement)
        else:
            conn.executescript(sql_text)
