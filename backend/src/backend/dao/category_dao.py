"""分类数据访问。"""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Session, select

from backend.entity.model.category import Category


def list_all(session: Session) -> list[Category]:
    statement = select(Category).order_by(Category.create_time.asc(), Category.id.asc())
    return list(session.exec(statement).all())


def get(session: Session, category_id: int) -> Category | None:
    return session.get(Category, category_id)


def get_by_name(session: Session, name: str, exclude_id: int | None = None) -> Category | None:
    statement = select(Category).where(Category.name == name)
    if exclude_id is not None:
        statement = statement.where(Category.id != exclude_id)
    return session.exec(statement).first()


def create(session: Session, name: str) -> Category:
    now = datetime.now()
    category = Category(name=name, create_time=now, update_time=now)
    session.add(category)
    session.flush()
    return category


def delete(session: Session, category: Category) -> None:
    session.delete(category)
