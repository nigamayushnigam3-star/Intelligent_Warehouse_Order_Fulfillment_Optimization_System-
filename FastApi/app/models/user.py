from sqlalchemy import Column, BigInteger, String, Text, Boolean, DateTime, ForeignKey, text

from app.db.base import Base


class User(Base):

    __tablename__ = "users"

    user_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    tenant_id = Column(
        BigInteger,
        ForeignKey("tenants.tenant_id"),
        nullable=True  
    )

    name = Column(
        String(150),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password_hash = Column(
        Text,
        nullable=False
    )

    is_active = Column(
        Boolean,
        server_default=text("TRUE")
    )

    created_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )