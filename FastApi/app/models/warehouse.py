from sqlalchemy import Column, BigInteger, String, Text, DateTime, ForeignKey, text

from app.db.base import Base


class Warehouse(Base):

    __tablename__ = "warehouses"

    warehouse_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    tenant_id = Column(
        BigInteger,
        ForeignKey("tenants.tenant_id")
    )

    warehouse_name = Column(
        String(150),
        nullable=False
    )

    address = Column(
        Text
    )

    status = Column(
        String(20),
        server_default=text("'active'")
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )