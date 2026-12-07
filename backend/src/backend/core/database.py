"""SQLite 引擎与会话管理。"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine

from backend.core.config import DB_PATH
from backend.entity import model  # noqa: F401  需要扫描全部实体代码才能正常建表

logger = logging.getLogger(__name__)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}",
    # pywebview api调用存在跨线程的情况，需要关闭同线程检查
    connect_args={"check_same_thread": False, "timeout": 30},
)


# 监听连接事件
@event.listens_for(engine, "connect")
def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    cursor = dbapi_connection.cursor()
    try:
        # 启用预写日志模式
        cursor.execute("PRAGMA journal_mode=WAL")
        # 锁超时等待时间
        cursor.execute("PRAGMA busy_timeout=30000")
    finally:
        cursor.close()


def init_db() -> None:
    """注册全部表模型并创建缺失的表。"""
    SQLModel.metadata.create_all(engine)
    logger.info("数据表初始化完成：%s", DB_PATH)


@contextmanager
def session_scope() -> Iterator[Session]:
    """每次调用独立会话：成功提交，异常回滚，最终关闭。"""
    session = Session(engine, expire_on_commit=False)
    try:
        # 作为 with session_scope() as session的调用实例
        yield session
        session.commit()
    except ValueError as exc:
        # 业务校验失败（如重名、对象不存在），记录后原样抛给前端
        session.rollback()
        logger.warning("事务回滚：%s", exc)
        raise
    except Exception:
        session.rollback()
        logger.exception("事务回滚：未预期异常")
        raise
    finally:
        session.close()
