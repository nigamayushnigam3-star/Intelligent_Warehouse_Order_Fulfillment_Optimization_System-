from sqlalchemy import (
    Column, BigInteger, Integer, DateTime,
    ForeignKey, CheckConstraint, UniqueConstraint, text
)

from app.db.base import Base


class Inventory(Base):

    __tablename__ = "inventory"

    __table_args__ = (
        CheckConstraint(
            "available_quantity >= 0",
            name="check_available_quantity"
        ),
        CheckConstraint(
            "reserved_quantity >= 0",
            name="check_reserved_quantity"
        ),
        UniqueConstraint(
            "warehouse_id",
            "product_id",
            name="unique_warehouse_product"
        ),
    )

    inventory_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    warehouse_id = Column(
        BigInteger,
        ForeignKey("warehouses.warehouse_id")
    )

    product_id = Column(
        BigInteger,
        ForeignKey("products.product_id")
    )

    available_quantity = Column(
        Integer,
        server_default=text("0")
    )

    reserved_quantity = Column(
        Integer,
        server_default=text("0")
    )

    updated_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )