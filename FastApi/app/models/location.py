from sqlalchemy import (
    Column, BigInteger, String, Text, DateTime,
    Numeric, ForeignKey, CheckConstraint, text
)

from app.db.base import Base


class Location(Base):

    __tablename__ = "locations"

    __table_args__ = (
        CheckConstraint(
            "location_type IN ('warehouse', 'customer', 'hub', 'routing_point')",
            name="check_location_type"
        ),
    )

    location_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    tenant_id = Column(
        BigInteger,
        ForeignKey("tenants.tenant_id"),
        nullable=False
    )

    location_name = Column(
        String(150),
        nullable=False
    )

    address = Column(
        Text
    )

    latitude = Column(
        Numeric(10, 7)
    )

    longitude = Column(
        Numeric(10, 7)
    )

    location_type = Column(
        String(30),
        nullable=False
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )