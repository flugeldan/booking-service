from app.repositories.base import BaseRepository
from app.models.refund import Refund, RefundStatus
from sqlalchemy import select

class RefundRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, Refund)

    async def save(self, refund: Refund):
        self.db.add(refund)
        await self.db.refresh(refund)

        return refund
    
    async def add_many(self, refunds: list[Refund]):
        self.db.add_all(refunds)
    
    async def get_by_user_id(self, user_id: int):

        stmt = select(Refund).where(Refund.send_to == user_id)

        result = await self.db.execute(stmt)

        refunds = result.scalars().all()

        return refunds
    
    async def get_pending_refunds(self) -> list[Refund]:
        stmt = select(Refund).where(Refund.status == RefundStatus.pending)

        result = await self.db.execute(stmt)

        pending_refunds = result.scalars().all()

        return pending_refunds
        