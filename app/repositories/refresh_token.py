from __future__ import annotations
from app.models.refresh_token import RefreshToken
from app.repositories.base import BaseRepository
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select, delete
from datetime import datetime, timedelta, timezone


class RefreshTokenRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, RefreshToken)

    async def insert_token_on_conflict(self, user_id: int, token: str):

        stmt = (insert(RefreshToken).values(user_id=user_id, refresh_token=token).
                on_conflict_do_update(
                    index_elements=["user_id"], # по какому столбу конфликт
                     set_={"refresh_token": token, "expires_at": datetime.now(timezone.utc) + timedelta(days=30)}
                ))
        
        await self.db.execute(stmt)
        await self.db.commit()

    async def get_by_token(self, token: str) -> RefreshToken | None:
        stmt = (select(RefreshToken).
                where(RefreshToken.token == token))
        result = await self.db.execute(stmt)
        db_token= result.scalar_one_or_none()

        return db_token
    
    async def remove(self, user_id: int):
        stmt = delete(RefreshToken).where(RefreshToken.user_id == user_id)
        await self.db.execute(stmt)
        await self.db.commit()

    

        