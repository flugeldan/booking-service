from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional
from app.models.room import RoomType, RoomStatus
from decimal import Decimal
from enum import Enum
from app.core.config import settings
class SortBy(str, Enum):
    price_asc = "price_asc"
    price_desc = "price_desc"
    capacity_asc = "capacity_asc"
    capacity_desc = "capacity_desc"

class RoomCreate(BaseModel):
    name: str
    capacity: int
    city: str
    address: str 
    room_type: RoomType
    description: str
    price_per_hour: Decimal

    @field_validator("price_per_hour")
    @classmethod
    def validate_price(cls, value):
        if value < settings.MIN_PRICE:
            raise ValueError(f"Цена должна быть не менее {settings.MIN_PRICE}")
        return value



class RoomUpdate(BaseModel):
    name: Optional[str] = None
    capacity: Optional[int] = None
    city: Optional[str] = None
    address: Optional[str] = None
    room_type: Optional[RoomType] = None
    description: Optional[str] = None
    price_per_hour: Optional[Decimal] = None
    @field_validator("price_per_hour")
    @classmethod
    def validate_price(cls, value):
        if value is None:
            return value
        if value < settings.MIN_PRICE:
            raise ValueError(f"Цена должна быть не менее {settings.MIN_PRICE}")
        return value




class RoomResponse(BaseModel):
    
    id: int
    owner_id: int
    name: str 
    capacity: int 
    city: str 
    address: str 
    room_type: RoomType
    price_per_hour: Decimal
    status: RoomStatus
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

    






    
