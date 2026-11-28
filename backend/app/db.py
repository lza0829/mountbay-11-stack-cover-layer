import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

数据目录 = Path(os.environ.get("数据目录", Path(__file__).resolve().parent.parent / "data"))
预置目录 = Path(
    os.environ.get("预置目录")
    or (Path(__file__).resolve().parent.parent.parent / "fixtures")
)
库路径 = 数据目录 / "载界.db"


def 连接() -> sqlite3.Connection:
    数据目录.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(库路径)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


@contextmanager
def 写事务(超时: float = 5.0):
    """BEGIN IMMEDIATE 写事务：写入与真相源刷新同票；锁竞争超时即失败闭。

    事务未提交前进程被杀，SQLite 日志保证整笔回滚到叠前水位。
    """
    数据目录.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(库路径, timeout=超时, isolation_level=None)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    try:
        c.execute("BEGIN IMMEDIATE")
        yield c
        c.commit()
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()
