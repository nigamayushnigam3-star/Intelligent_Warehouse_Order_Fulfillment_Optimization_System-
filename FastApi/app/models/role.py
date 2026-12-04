from sqlalchemy import Column, BigInteger, String, Text, DateTime, text

from app.db.base import Base


class Role(Base):

    __tablename__ = "roles"

    role_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    role_name = Column(
        String(50),
        unique=True,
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