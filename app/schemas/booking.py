from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal
from app.models.booking import BookingStatus



class BookingCreate(BaseModel):
    room_id: int 
    start_time: datetime
    end_time: datetime

    model_config = ConfigDict(from_attributes=True)



class BookingResponse(BaseModel):
    id: int 
    user_id: int
    room_id: int 

    start_time: datetime
    end_time: datetime

    status: BookingStatus

    total_price: Decimal

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


