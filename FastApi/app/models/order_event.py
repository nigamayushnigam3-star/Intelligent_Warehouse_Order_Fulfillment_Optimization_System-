from sqlalchemy import (
    Column, BigInteger, String, Text,
    DateTime, ForeignKey, text
)

from app.db.base import Base


class OrderEvent(Base):

    __tablename__ = "order_events"

    event_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    order_id = Column(
        BigInteger,
        ForeignKey("orders.order_id")
    )

    event_type = Column(
        String(50),
        nullable=False
    )

    description = Column(
        Text
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )