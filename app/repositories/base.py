from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete




class BaseRepository():
    def __init__(self, db: AsyncSession, model):
        self.db = db 
        self.model = model

    async def get_by_id(self, id: int):
        result = await self.db.execute(select(self.model).
                                 where(self.model.id == id))
        return result.scalar_one_or_none()
    
    async def delete_by_id(self, id: int):
        result = await self.db.execute(delete(self.model).
                                       where(self.model.id == id))
        
        await self.db.commit()
        return result.rowcount > 0
