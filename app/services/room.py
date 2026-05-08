from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.room import RoomRepository
from app.repositories.booking import BookingRepository
from app.repositories.refund import RefundRepository
from app.models.refund import Refund
from app.models.room import Room, RoomType
from app.schemas.room import SortBy, RoomCreate, RoomUpdate
from datetime import datetime, timedelta, timezone
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError, ValidationError, BusinessLogicError
from decimal import Decimal
from app.models.room import RoomStatus
class RoomService:
    def __init__(self, db: AsyncSession):
        self.room_repo = RoomRepository(db=db)
        self.booking_repo = BookingRepository(db=db)
        self.refund_repo = RefundRepository(db=db)

    async def create_room(self, data: RoomCreate, user_id: int) -> Room:

        room = Room(owner_id=user_id,name=data.name, capacity=data.capacity, 
                    city=data.city,address = data.address, room_type = data.room_type, 
                    price_per_hour = data.price_per_hour, description=data.description)
        
        room = await self.room_repo.save(room)

        return room
    
    async def remove_room(self, room_id: int, user_id: int):
        room = await self.room_repo.get_by_id(room_id)
        if not room:
            raise NotFoundError("Комната не найдена")
        if room.owner_id != user_id:
            raise ForbiddenError("Нет прав")
    
        near_bookings = await self.booking_repo.get_near_bookings(room_id=room_id)
        if near_bookings:
            raise BusinessLogicError("Невозможно удалить — есть скорые брони")
    
        future_bookings = await self.booking_repo.get_future_bookings(room_id=room_id)
        pending_bookings = await self.booking_repo.get_pending_bookings(room_id=room_id)
    
        refunds = []
        for booking in future_bookings:
            refund = Refund(
                send_to=booking.user_id,booking_id=booking.id,amount=booking.total_price + booking.total_price * Decimal("0.2"))
            
            refunds.append(refund)
    
        await self.refund_repo.add_many(refunds)
    
        all_booking_ids = [b.id for b in future_bookings] + [b.id for b in pending_bookings]
        if all_booking_ids:
            await self.booking_repo.cancel_bookings_and_flush(all_booking_ids)
    

        room.status = RoomStatus.inactive
        room.is_deleted = True
        await self.room_repo.save(room)




    async def change_info(self, room_id: int, user_id: int, data: RoomUpdate):
        room = await self.room_repo.get_by_id(room_id)
        if not room:
            raise NotFoundError


        if room.owner_id != user_id:
            raise ForbiddenError

        new_params = data.model_dump(exclude_none=True)
        updated_room = await self.room_repo.update_room(room_id=room_id, new_params=new_params)
        if not updated_room:
            raise NotFoundError
        return updated_room
    
    async def get_available_rooms(self, start_time: datetime, end_time: datetime, capacity: int | None = None, cities: list[str] | None = None, 
                                  room_types: list[RoomType] | None = None, sort_by: SortBy | None = None,) -> list[Room]:
            if start_time >= end_time:
                raise ValidationError
            if start_time < datetime.now(timezone.utc):
                raise ValidationError
        
            return await self.room_repo.get_available_rooms(start_time, end_time, capacity,
                                                  cities, sort_by, room_types)
    
    

    

    async def delete_preview(self, room_id: int) -> Decimal:
        room = await self.room_repo.get_by_id(room_id)
        if not room:
            raise NotFoundError
        
        total_fine = Decimal("0.0")
        future_bookings = await self.booking_repo.get_future_bookings(room_id=room_id)

        for booking in future_bookings:
            total_fine += booking.total_price + booking.total_price * Decimal("0.2")

        return total_fine

        


        
        
        


        


    


    