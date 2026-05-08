from __future__ import annotations
from app.repositories.base import BaseRepository
from app.models.booking import Booking, BookingStatus
from sqlalchemy import and_, exists, select, update
from datetime import datetime, timedelta, timezone
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError, ValidationError, BusinessLogicError
class BookingRepository(BaseRepository):

    def __init__(self, db):
        super().__init__(db, Booking)


    async def save(self, booking) -> Booking:
        self.db.add(booking)

        await self.db.commit()

        await self.db.refresh(booking)

        return booking
    
    async def get_bookings_by_user_id(self, user_id: int) -> list[Booking] | None:
        stmt = select(Booking).where(Booking.user_id == user_id)

        result = await self.db.execute(stmt)

        bookings = result.scalars().all()

        return bookings
    
    async def get_near_bookings(self, room_id: int) -> list[Booking]:
        """Для тех что < 3 дней, нельзя отменить"""
        three_days_date = datetime.now(timezone.utc) + timedelta(days=3)

        stmt = select(Booking).where(and_(
            Booking.room_id == room_id,
            Booking.status == BookingStatus.confirmed,
            Booking.start_time <= three_days_date,
        ))
        
        result = await self.db.execute(stmt)

        return result.scalars().all()

    
    async def get_future_bookings(self, room_id: int) -> list[Booking]:
        """Для тех что можно отменить со штрафом"""
        three_days_date = datetime.now(timezone.utc) + timedelta(days=3)

        stmt = select(Booking).where(and_(
            Booking.room_id == room_id,
            Booking.status == BookingStatus.confirmed,
            Booking.start_time > three_days_date,
            Booking.start_time > datetime.now(timezone.utc)
        ))

        result = await self.db.execute(stmt)

        return result.scalars().all()
    
    async def cancel_without_commit(self, booking_id: int) -> None:
        await self.db.execute(update(Booking).where(Booking.id == booking_id).values(status = BookingStatus.cancelled))

    



    async def cancel_bookings(self, booking_ids: list[int]):
        #для селери
        stmt = update(Booking).where(Booking.id.in_(booking_ids)).values(status = BookingStatus.cancelled)

        await self.db.execute(stmt)


    async def cancel_bookings_and_flush(self, booking_ids: list[int]) -> None:
        stmt = update(Booking).where(
        Booking.id.in_(booking_ids)).values(status=BookingStatus.cancelled)

        result = await self.db.execute(stmt)

        print(f"ROWS UPDATED: {result.rowcount}")
        await self.db.flush()
        print("FLUSH DONE")




    
    
    async def check_and_lock(self, booking_id: int) -> Booking:

        stmt = select(Booking).where(Booking.id == booking_id).with_for_update()

        result = await self.db.execute(stmt)

        booking = result.scalar_one_or_none()
        
        if not booking:
            raise NotFoundError("Бронь не найдена")
        
        if booking.status == BookingStatus.confirmed:
            raise ConflictError("Бронь уже подтверждена")
        
        overlap = exists().where(and_(Booking.status == BookingStatus.confirmed,
                                             Booking.room_id == booking.room_id,
                                             Booking.start_time < booking.end_time,
                                             Booking.end_time > booking.start_time,
                                             Booking.id != booking.id))
        taken = await self.db.execute(select(overlap))

        if taken.scalar():
            raise ConflictError("Апартаменты заняты")
        
        return booking
    
    async def confirm(self, booking: Booking) -> Booking:
        booking.status = BookingStatus.confirmed
        booking.paid_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(booking)
        return booking
    
    async def get_expired_pending(self):
        pass

    async def get_pending_bookings(self, room_id: int) -> list[Booking]:
        stmt = select(Booking).where(
            and_(
                Booking.room_id == room_id,
                Booking.status == BookingStatus.pending))
        
        result = await self.db.execute(stmt)
        return result.scalars().all()
    

