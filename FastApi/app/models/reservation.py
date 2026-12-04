from sqlalchemy import (
    Column, BigInteger, Integer, String, DateTime,
    ForeignKey, CheckConstraint, text
)

from app.db.base import Base


class Reservation(Base):

    __tablename__ = "reservations"

    __table_args__ = (
        CheckConstraint(
            "reserved_quantity > 0",
            name="check_reserved_quantity"
        ),
    )

    reservation_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    order_id = Column(
        BigInteger,
        ForeignKey("orders.order_id")
    )

    inventory_id = Column(
        BigInteger,
        ForeignKey("inventory.inventory_id")
    )

    warehouse_id = Column(
        BigInteger,
        ForeignKey("warehouses.warehouse_id")
    )

    reserved_quantity = Column(
        Integer,
        nullable=False
    )

    status = Column(
        String(30),
        server_default=text("'active'")
    )

    reserved_status = Column(
        String(30)
    )

    expires_at = Column(
        DateTime
    )

    release_at = Column(
        DateTime
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )