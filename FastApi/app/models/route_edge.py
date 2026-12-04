from sqlalchemy import (
    Column, BigInteger, Numeric, Boolean,
    ForeignKey, CheckConstraint, UniqueConstraint, text
)

from app.db.base import Base


class RouteEdge(Base):

    __tablename__ = "route_edges"

    __table_args__ = (
        CheckConstraint(
            "distance >= 0",
            name="check_route_edge_distance"
        ),
        UniqueConstraint(
            "source_location_id",
            "destination_location_id",
            name="unique_route_edge"
        ),
    )

    edge_id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    source_location_id = Column(
        BigInteger,
        ForeignKey("locations.location_id") 
    )

    destination_location_id = Column(
        BigInteger,
        ForeignKey("locations.location_id")
    )

    distance = Column(
        Numeric(10, 2),
        nullable=False
    )

    is_blocked = Column(
        Boolean,
        server_default=text("FALSE")
    )