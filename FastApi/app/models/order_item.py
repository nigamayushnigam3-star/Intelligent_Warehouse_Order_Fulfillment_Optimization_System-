from sqlalchemy import (
    Column, BigInteger, Integer, Numeric,
    ForeignKey, CheckConstraint
)
from app.db.base import Base
class OrderItem(Base):

    __tablename__ = "order_items" 

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="check_order_item_quantity"
        ),
        CheckConstraint(
            "unit_price >= 0",
            name="check_order_item_unit_price"
        ),
    )

    order_item_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    ) 

    order_id = Column(
        BigInteger,
        ForeignKey("orders.order_id", ondelete="CASCADE")
    )

    product_id = Column(
        BigInteger,
        ForeignKey("products.product_id")
    )

    quantity = Column(
        Integer,
        nullable=False
    )

    unit_price = Column(
        Numeric(12, 2),
        nullable=False
    )