# src/crud/video_embedding.py
from uuid import UUID
from typing import Optional, List
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.video_embedding import VideoEmbedding


async def upsert_and_get_video_embedding(
    db: AsyncSession,
    user_id: UUID,
    url: str,
    title: Optional[str] = None,
    author: Optional[str] = None,
    avg_embedding: Optional[List[float]] = None,
) -> VideoEmbedding:
    """
    Upsert: insert new or update title/author/avg_embedding if already exists.
    Always returns the current VideoEmbedding row.
    """
    stmt = (
        insert(VideoEmbedding)
        .values(
            user_id=user_id,
            url=url,
            title=title,
            author=author,
            avg_embedding=avg_embedding,
            # created_at / updated_at handled by DB defaults
        )
        .on_conflict_do_update(
            index_elements=["user_id", "url"],
            set_={
                "title": stmt.excluded.title,
                "author": stmt.excluded.author,
                "avg_embedding": stmt.excluded.avg_embedding,
                "updated_at": func.now(),
            },
        )
        .returning(VideoEmbedding)   # ← this is key
    )

    result = await db.execute(stmt)
    embedding = result.scalar_one()   # returns one VideoEmbedding instance

    await db.commit()

    return embedding