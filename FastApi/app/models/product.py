from sqlalchemy import Column, BigInteger, String, Text, DateTime, ForeignKey, Numeric, CheckConstraint, UniqueConstraint, text

from app.db.base import Base


class Product(Base):

    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint(
            "unit_price >= 0",
            name="check_product_unit_price"
        ),
        UniqueConstraint(
            "tenant_id",
            "sku",
            name="unique_tenant_sku"
        ),
    )

    product_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    tenant_id = Column(
        BigInteger,
        ForeignKey("tenants.tenant_id")
    )

    sku = Column(
        String(100),
        nullable=False
    )

    product_name = Column(
        String(150),
        nullable=False
    )

    description = Column(
        Text
    )

    unit_price = Column(
        Numeric(12, 2),
        server_default=text("0"),
        nullable=False
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )