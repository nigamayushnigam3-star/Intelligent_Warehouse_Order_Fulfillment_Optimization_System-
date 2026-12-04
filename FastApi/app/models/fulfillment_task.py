from sqlalchemy import (
    Column, BigInteger, String, DateTime,
    ForeignKey, text
)

from app.db.base import Base


class FulfillmentTask(Base):

    __tablename__ = "fulfillment_tasks"

    task_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    order_id = Column(
        BigInteger,
        ForeignKey("orders.order_id")
    )

    warehouse_id = Column(
        BigInteger,
        ForeignKey("warehouses.warehouse_id")
    )

    task_type = Column(
        String(30),
        nullable=False
    )

    status = Column(
        String(30),
        server_default=text("'pending'")
    )

    assigned_to = Column(
        BigInteger,
        ForeignKey("users.user_id")
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )