from sqlalchemy import (
    Column, BigInteger, String, Text,
    DateTime, ForeignKey, text
)

from app.db.base import Base


class AuditLog(Base):

    __tablename__ = "audit_logs"

    audit_log_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    tenant_id = Column(
        BigInteger,
        ForeignKey("tenants.tenant_id"),
        nullable=False
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.user_id", ondelete="SET NULL")
    )

    action = Column(
        String(100),
        nullable=False
    )

    description = Column(
        Text
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )