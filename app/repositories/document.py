import uuid
from typing import Optional, Sequence
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document, SourceEnum, StatusEnum
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(Document, db_session)

    async def create_document(self, document_obj: Document) -> Document:
        """Saves a new Document registry entry."""
        return await self.create(document_obj)

    async def get_document(
        self,
        document_id: uuid.UUID,
        organization_id: Optional[str] = None,
    ) -> Optional[Document]:
        """Retrieves a Document registry entry by its ID."""
        if organization_id is None:
            return await self.get(document_id)
        query = select(self.model).where(
            self.model.id == document_id,
            self.model.organization_id == organization_id,
        )
        result = await self.db_session.execute(query)
        return result.scalars().first()

    async def get_document_by_checksum(
        self,
        checksum: str,
        organization_id: Optional[str] = None,
    ) -> Optional[Document]:
        """Retrieves a Document registry entry by its checksum."""
        query = select(self.model).where(self.model.checksum == checksum)
        if organization_id is not None:
            query = query.where(self.model.organization_id == organization_id)
        result = await self.db_session.execute(query)
        return result.scalars().first()

    async def list_documents(
        self,
        source: Optional[SourceEnum] = None,
        status: Optional[StatusEnum] = None,
        sort_by: str = "uploaded_at",
        sort_order: str = "desc",
        skip: int = 0,
        limit: int = 100,
        organization_id: Optional[str] = None,
    ) -> Sequence[Document]:
        """Lists Document entries with optional filters and dynamic sorting."""
        query = select(self.model)
        if organization_id is not None:
            query = query.where(self.model.organization_id == organization_id)
        if source:
            query = query.where(self.model.source == source)
        if status:
            query = query.where(self.model.status == status)

        # Apply sorting dynamically
        sort_col = getattr(self.model, sort_by, self.model.uploaded_at)
        if sort_order == "desc":
            query = query.order_by(sort_col.desc())
        else:
            query = query.order_by(sort_col.asc())

        query = query.offset(skip).limit(limit)
        result = await self.db_session.execute(query)
        return result.scalars().all()

    async def update_status(
        self, document_id: uuid.UUID, new_status: StatusEnum
    ) -> Optional[Document]:
        """Updates the status of a document."""
        # Using UPDATE statement with RETURNING
        query = (
            update(self.model)
            .where(self.model.id == document_id)
            .values(status=new_status)
            .returning(self.model)
        )
        result = await self.db_session.execute(query)
        return result.scalars().first()
