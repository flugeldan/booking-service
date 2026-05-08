from fastapi import Depends, HTTPException, APIRouter, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.booking import BookingCreate, BookingResponse
from app.models.booking import Booking
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.booking import BookingService
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError, ValidationError, BusinessLogicError
from decimal import Decimal

router = APIRouter(prefix="/booking", tags=["bookings"])

@router.post("/create", response_model=BookingResponse)
async def create_booking(data: BookingCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BookingService(db=db)
    try:
        booking = await service.create_booking(user_id= user.id, data=data)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail =str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail = str(e))
    return booking
@router.get("/", response_model = list[BookingResponse])
async def get_bookings(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BookingService(db=db)    
    user_bookings = await service.get_user_bookings(user_id=user.id)
    return user_bookings

@router.post("/confirm/{booking_id}", response_model= BookingResponse)
async def confirm_booking(booking_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BookingService(db=db)
    try:
        confirmed_booking = await service.confirm_booking(booking_id=booking_id, user_id=user.id)
    except BusinessLogicError as e:
        raise HTTPException(status_code= 400, detail=str(e))
    except ForbiddenError as e:
        raise HTTPException(status_code= 403, detail = str(e))
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return confirmed_booking
    
@router.post("/cancel/{booking_id}", response_model = BookingResponse)
async def cancel_booking(booking_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BookingService(db=db)

    try:
        cancelled_booking = await service.cancel_booking(booking_id=booking_id, user_id=user.id)
    except NotFoundError as e:
        raise HTTPException(status_code= 404, detail=str(e))
    except ForbiddenError as e:
        raise HTTPException(status_code = 403, detail = str(e))
    return cancelled_booking





@router.get("/{booking_id}", response_model = BookingResponse)
async def get_booking(booking_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BookingService(db=db)

    try:
        booking = await service.booking_info(booking_id=booking_id, user_id=user.id)
    except ForbiddenError as e:
        raise HTTPException(status_code = 403, detail = str(e))
    except NotFoundError as e:
        raise HTTPException(status_code = 404, detail = str(e))
    return booking

    
    
