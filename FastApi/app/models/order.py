from sqlalchemy import (
    Column, BigInteger, String, Integer, DateTime,
    ForeignKey, UniqueConstraint, text
)

from app.db.base import Base


class Order(Base):

    __tablename__ = "orders"

    __table_args__ = (
        UniqueConstraint(
            "idempotency_key",
            name="unique_idempotency_key"
        ),
    )

    order_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.user_id")
    )

    warehouse_id = Column(
        BigInteger,
        ForeignKey("warehouses.warehouse_id")
    )

    status = Column(
        String(30),
        server_default=text("'pending'")
    )

    priority = Column(
        Integer,
        server_default=text("0")
    )

    idempotency_key = Column(
        String(150),
        unique=True
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )