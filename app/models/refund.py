
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Boolean, DateTime, Integer, func, DECIMAL, Enum, ForeignKey, TIMESTAMP, Numeric, Index
from app.db.base import Base
from datetime import datetime, timezone
from decimal import Decimal
import enum

class RefundStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
class Refund(Base):

    __tablename__ = "refunds"

    id: Mapped[int] = mapped_column(primary_key=True)
    send_to: Mapped[int] = mapped_column(ForeignKey("users.id"))
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"))


    status: Mapped[RefundStatus] = mapped_column(Enum(RefundStatus), default=RefundStatus.pending)


    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))


    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default= lambda: datetime.now(timezone.utc))





