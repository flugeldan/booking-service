from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Boolean, DateTime, Integer, func, DECIMAL, Enum, ForeignKey
from datetime import datetime, timezone
from app.db.base import Base
from decimal import Decimal
from sqlalchemy import Numeric
from typing import Optional
import enum

class RoomType(str, enum.Enum):
    meeting_room = "meeting_room"
    private_office = "private_office"
    event_hall = "event_hall"
    coworking = "coworking"
    apartment = "apartment"

class RoomStatus(str, enum.Enum):
    active = "active"
    maintenance = "maintenance"
    inactive = "inactive"

class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    city: Mapped[str] = mapped_column(String, nullable=False)
    address: Mapped[str] = mapped_column(String, nullable=False)
    room_type: Mapped[RoomType] = mapped_column(Enum(RoomType))
    price_per_hour: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    status: Mapped[RoomStatus] = mapped_column(Enum(RoomStatus), default=RoomStatus.active) 
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
