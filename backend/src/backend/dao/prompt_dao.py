"""Prompt 数据访问。"""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Session, select

from backend.entity.model.prompt import Prompt


def list_all(session: Session) -> list[Prompt]:
    statement = select(Prompt).order_by(Prompt.update_time.desc(), Prompt.id.desc())
    return list(session.exec(statement).all())


def get(session: Session, prompt_id: int) -> Prompt | None:
    return session.get(Prompt, prompt_id)


def list_ids_by_category(session: Session, category_id: int) -> list[int]:
    statement = select(Prompt.id).where(Prompt.category_id == category_id)
    return [prompt_id for prompt_id in session.exec(statement).all() if prompt_id is not None]


def create(session: Session, title: str, content: str, category_id: int) -> Prompt:
    now = datetime.now()
    prompt = Prompt(
        title=title,
        content=content,
        category_id=category_id,
        create_time=now,
        update_time=now,
    )
    session.add(prompt)
    session.flush()
    return prompt


def delete(session: Session, prompt: Prompt) -> None:
    session.delete(prompt)


def delete_by_category(session: Session, category_id: int) -> None:
    statement = select(Prompt).where(Prompt.category_id == category_id)
    for prompt in session.exec(statement).all():
        session.delete(prompt)
