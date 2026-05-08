from datetime import datetime, timedelta, timezone
from app.repositories.booking import BookingRepository
from app.schemas.booking import BookingCreate, BookingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.booking import Booking, BookingStatus
from decimal import Decimal
from app.models.refund import Refund
from app.repositories.refund import RefundRepository
from app.repositories.room import RoomRepository
from app.core.payment import process_payment
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError, ValidationError, BusinessLogicError






class BookingService:
    def __init__(self, db: AsyncSession):
        self.booking_repo = BookingRepository(db=db)
        self.refund_repo = RefundRepository(db=db)
        self.room_repo = RoomRepository(db=db)
        
    async def create_booking(self, user_id: int, data: BookingCreate):
        booking_hours = Decimal(str((data.end_time - data.start_time).total_seconds() / 3600))
        room = await self.room_repo.get_by_id(data.room_id)

        if data.start_time >= data.end_time:
            raise ValidationError("start_time должен быть раньше end_time")
        if data.start_time < datetime.now(timezone.utc):
            raise ValidationError("Нельзя бронировать в прошлом")
        if not room:
            raise NotFoundError("Комната не найдена")
        
        total_price = booking_hours * room.price_per_hour
        booking = Booking(user_id=user_id, room_id=data.room_id, start_time=data.start_time, 
                          end_time=data.end_time, total_price=total_price)
        
        await self.booking_repo.save(booking)

        return booking
    
    async def booking_info(self, booking_id: int, user_id: int):
        booking = await self.booking_repo.get_by_id(booking_id)

        if not booking:
            raise NotFoundError("Букинг не найден")
        
        if booking.user_id != user_id:
            raise ForbiddenError("Не ваша бронь")
        
        return booking
    
    async def get_user_bookings(self, user_id: int) -> list[Booking]:

        bookings = await self.booking_repo.get_bookings_by_user_id(user_id)

        return bookings
    
    async def confirm_booking(self, booking_id: int, user_id: int) -> Booking:
        booking = await self.booking_repo.check_and_lock(booking_id)
        if booking.user_id != user_id:
            raise ForbiddenError("Не ваш букинг")
        
        paid = await process_payment(booking.user_id, booking.total_price)
        if not paid:
            raise BusinessLogicError("Ошибка оплаты")
        return await self.booking_repo.confirm(booking)

        

        



    async def cancel_booking(self, booking_id: int, user_id: int) -> Booking:
        booking = await self.booking_repo.get_by_id(booking_id)

        if not booking or booking.status != BookingStatus.confirmed:
            raise NotFoundError("Такого букинга не существует/букинг не оплачен")
        
        if booking.user_id != user_id:
            raise ForbiddenError("Нет прав")
        
        
        

        
        if booking.paid_at.date() == datetime.now(timezone.utc).date():
            refund = Refund(send_to=user_id, booking_id=booking.id, amount=booking.total_price)
        else:
            refund = Refund(send_to=user_id, booking_id=booking.id, amount= Decimal(booking.total_price / 2))
        booking.status = BookingStatus.cancelled

        await self.booking_repo.cancel_without_commit(booking_id=booking.id)

        await self.refund_repo.save(refund)

        return booking




        


        
        
        



