"""标签数据访问。"""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Session, select

from backend.entity.model.tag import Tag


def list_all(session: Session) -> list[Tag]:
    statement = select(Tag).order_by(Tag.create_time.asc(), Tag.id.asc())
    return list(session.exec(statement).all())


def get(session: Session, tag_id: int) -> Tag | None:
    return session.get(Tag, tag_id)


def get_by_name(session: Session, name: str, exclude_id: int | None = None) -> Tag | None:
    statement = select(Tag).where(Tag.name == name)
    if exclude_id is not None:
        statement = statement.where(Tag.id != exclude_id)
    return session.exec(statement).first()


def create(session: Session, name: str, color: str) -> Tag:
    now = datetime.now()
    tag = Tag(name=name, color=color, create_time=now, update_time=now)
    session.add(tag)
    session.flush()
    return tag


def delete(session: Session, tag: Tag) -> None:
    session.delete(tag)
