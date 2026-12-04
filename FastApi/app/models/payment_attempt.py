from sqlalchemy import (
    Column, BigInteger, String, Numeric,
    DateTime, ForeignKey, CheckConstraint, text
)

from app.db.base import Base


class Payment(Base):

    __tablename__ = "payments"

    __table_args__ = (
        CheckConstraint(
            "amount >= 0",
            name="check_payment_amount"
        ),
    )

    payment_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    order_id = Column(
        BigInteger,
        ForeignKey("orders.order_id")
    )

    amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    status = Column(
        String(30),
        server_default=text("'pending'")
    )

    transaction_reference = Column(
        String(150)
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )