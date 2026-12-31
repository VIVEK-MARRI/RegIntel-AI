from typing import Iterable, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chunk import DocumentChunk
from app.models.document import Document


class CitationValidator:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def validate(
        self,
        *,
        organization_id: str,
        chunk_ids: Iterable[str],
    ) -> List[str]:
        valid_ids: set[str] = set()
        normalized = [str(chunk_id) for chunk_id in chunk_ids if chunk_id]
        if not normalized:
            return []
        parsed = []
        for chunk_id in normalized:
            try:
                parsed.append(UUID(chunk_id))
            except ValueError:
                continue
        if not parsed:
            return []
        stmt = (
            select(DocumentChunk.id)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(
                DocumentChunk.id.in_(parsed),
                Document.organization_id == organization_id,
            )
        )
        rows = (await self.db_session.execute(stmt)).scalars().all()
        valid_ids.update(str(chunk_id) for chunk_id in rows)
        return [chunk_id for chunk_id in normalized if chunk_id in valid_ids]
