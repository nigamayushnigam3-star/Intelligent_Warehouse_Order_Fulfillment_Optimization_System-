from sqlalchemy import Column, BigInteger, ForeignKey

from app.db.base import Base


class UserRole(Base):

    __tablename__ = "user_roles"

    user_id = Column(
        BigInteger,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        primary_key=True
    )

    role_id = Column(
        BigInteger,
        ForeignKey("roles.role_id", ondelete="CASCADE"),
        primary_key=True
    )