from sqlalchemy import Column, BigInteger, String, DateTime, CheckConstraint, text
from app.db.base import Base


class Tenant(Base):

    __tablename__ = "tenants"

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="check_tenant_status"
        ),
    )

    tenant_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    name = Column(
        String(150),
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        server_default=text("'active'")
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )