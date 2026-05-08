from __future__ import annotations
from app.repositories.base import BaseRepository
from app.models.room import Room, RoomStatus, RoomType
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, and_, not_, exists, update
from app.models.booking import Booking, BookingStatus
from app.schemas.room import SortBy
from sqlalchemy import asc, desc
class RoomRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, Room)



    async def save(self, room: Room) -> Room:
        self.db.add(room)
        await self.db.commit()

        await self.db.refresh(room)
        
        return room
    

    
    async def get_by_owner_id(self, owner_id: int) -> list[Room]:
        stmt = select(Room).where(Room.owner_id == owner_id)

        result = await self.db.execute(stmt)

        room = result.scalars().all()

        return room

    
    async def update_room(self, room_id: int, new_params: dict) -> Room:
        stmt = update(Room).where(Room.id == room_id).values(new_params).returning(Room)

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()
    

    
    async def get_available_rooms(self, start_time: datetime, end_time: datetime,capacity: int | None = None, cities: list[str] | None = None, sort_by: SortBy | None = None, room_types: list[RoomType] | None = None) -> list[Room]:
        overlap = exists().where(and_(Booking.room_id == Room.id,
                                      Booking.status != BookingStatus.cancelled,
                                      Booking.start_time < end_time,
                                      Booking.end_time > start_time
                                      ))
        filters = [Room.status == RoomStatus.active, not_(overlap), Room.is_deleted == False]

        if room_types:
            filters.append(Room.room_type.in_(room_types))

        if capacity:
            filters.append(Room.capacity >= capacity)

        if cities:
            filters.append(Room.city.in_(cities))
        

        stmt = (select(Room).where(and_(*filters)))

        if sort_by == SortBy.price_asc:
            stmt = stmt.order_by(asc(Room.price_per_hour))
        elif sort_by == SortBy.price_desc:
            stmt = stmt.order_by(desc(Room.price_per_hour))
        elif sort_by == SortBy.capacity_asc:
            stmt = stmt.order_by(asc(Room.capacity))
        elif sort_by == SortBy.capacity_desc:
            stmt = stmt.order_by(desc(Room.capacity))

        result = await self.db.execute(stmt)

        return result.scalars().all()
    
    

        
