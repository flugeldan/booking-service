from __future__ import annotations
from app.repositories.base import BaseRepository
from sqlalchemy import update, select
from app.models.user import User
class UserRepository(BaseRepository):

    def __init__(self, db):
        super().__init__(db, User)


    async def create(self, user: User):
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).
                                 where(User.email == email))
        user = result.scalar_one_or_none()

        return user
    
    
    
    async def save(self, user: User): #что угодно

        await self.db.commit()
        await self.db.refresh(user)
    

        return user




