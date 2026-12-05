"""Prompt 与标签关联数据访问。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import delete
from sqlmodel import Session, select

from backend.entity.model.prompt_tag import PromptTag


def list_all(session: Session) -> list[PromptTag]:
    statement = select(PromptTag).order_by(PromptTag.id.asc())
    return list(session.exec(statement).all())


def list_by_prompt(session: Session, prompt_id: int) -> list[PromptTag]:
    statement = (
        select(PromptTag)
        .where(PromptTag.prompt_id == prompt_id)
        .order_by(PromptTag.id.asc())
    )
    return list(session.exec(statement).all())


def replace_for_prompt(session: Session, prompt_id: int, tag_ids: list[int]) -> None:
    """按传入顺序重写某个 Prompt 的标签关联。"""
    session.execute(delete(PromptTag).where(PromptTag.prompt_id == prompt_id))
    now = datetime.now()
    for tag_id in tag_ids:
        session.add(
            PromptTag(
                prompt_id=prompt_id,
                tag_id=tag_id,
                create_time=now,
                update_time=now,
            )
        )
    session.flush()


def delete_by_prompt_id(session: Session, prompt_id: int) -> None:
    session.execute(delete(PromptTag).where(PromptTag.prompt_id == prompt_id))


def delete_by_prompt_ids(session: Session, prompt_ids: list[int]) -> None:
    if not prompt_ids:
        return
    session.execute(delete(PromptTag).where(PromptTag.prompt_id.in_(prompt_ids)))


def delete_by_tag_id(session: Session, tag_id: int) -> None:
    session.execute(delete(PromptTag).where(PromptTag.tag_id == tag_id))
