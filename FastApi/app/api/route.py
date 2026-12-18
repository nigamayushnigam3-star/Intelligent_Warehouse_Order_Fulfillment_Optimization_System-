# =============================================
# ROUTE API
# =============================================
# Endpoints:
#   GET   /routes/locations              → Saari locations
#   GET   /routes/edges                  → Saare route edges
#   POST  /routes/shortest-path          → Dijkstra shortest path
#   PATCH /routes/edges/{id}/block       → Route block karo
#   PATCH /routes/edges/{id}/unblock     → Route unblock karo
#   POST  /routes/multi-stop             → Multi-stop optimal route
#
# Auth: JWT required
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.models.location import Location
from app.models.route_edge import RouteEdge
from app.schemas.route import (
    LocationResponse,
    RouteEdgeResponse,
    ShortestPathRequest,
    ShortestPathResponse,
    BlockEdgeResponse,
    MultiStopRequest,
    MultiStopResponse
)
from app.services.dijkstra_service import (
    find_shortest_path,
    get_all_locations,
    get_all_edges
)
from app.services.multistop_service import plan_multi_stop_route
from app.api.dependencies import get_current_user, require_roles

router = APIRouter(
    prefix="/routes",
    tags=["Routes"]
)


# -------------------------------------------------
# GET ALL LOCATIONS
# GET /routes/locations
# -------------------------------------------------
@router.get("/locations", response_model=list[LocationResponse])
def list_locations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    locations = get_all_locations(db, current_user.tenant_id)
    return [
        LocationResponse(
            location_id=loc.location_id,
            location_name=loc.location_name,
            location_type=loc.location_type,
            address=loc.address,
            latitude=float(loc.latitude) if loc.latitude else None,
            longitude=float(loc.longitude) if loc.longitude else None
        )
        for loc in locations
    ]


# -------------------------------------------------
# GET ALL EDGES
# GET /routes/edges
# -------------------------------------------------
@router.get("/edges", response_model=list[RouteEdgeResponse])
def list_edges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    edges = get_all_edges(db)
    return [
        RouteEdgeResponse(
            edge_id=e.edge_id,
            source_location_id=e.source_location_id,
            destination_location_id=e.destination_location_id,
            distance=float(e.distance),
            is_blocked=e.is_blocked
        )
        for e in edges
    ]


# -------------------------------------------------
# SHORTEST PATH — Dijkstra
# POST /routes/shortest-path
# Blocked routes automatically skip honge
# -------------------------------------------------
@router.post("/shortest-path", response_model=ShortestPathResponse)
def shortest_path(
    data: ShortestPathRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return find_shortest_path(
            db=db,
            source_id=data.source_location_id,
            dest_id=data.destination_location_id,
            tenant_id=current_user.tenant_id
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Route calculation failed.")


# -------------------------------------------------
# BLOCK A ROUTE EDGE
# PATCH /routes/edges/{edge_id}/block
# Is route ko block karo — Dijkstra skip karega
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.patch(
    "/edges/{edge_id}/block",
    response_model=BlockEdgeResponse
)
def block_edge(
    edge_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    edge = db.query(RouteEdge).filter(
        RouteEdge.edge_id == edge_id
    ).first()

    if not edge:
        raise HTTPException(status_code=404, detail="Route edge not found")

    if edge.is_blocked:
        raise HTTPException(status_code=400, detail="Route is already blocked")

    edge.is_blocked = True
    db.commit()

    return BlockEdgeResponse(
        edge_id=edge_id,
        is_blocked=True,
        message=f"Route edge {edge_id} blocked. Dijkstra will now reroute automatically."
    )


# -------------------------------------------------
# UNBLOCK A ROUTE EDGE
# PATCH /routes/edges/{edge_id}/unblock
# Is route ko unblock karo — Dijkstra use karega
# Auth: Admin / Warehouse Manager
# -------------------------------------------------
@router.patch(
    "/edges/{edge_id}/unblock",
    response_model=BlockEdgeResponse
)
def unblock_edge(
    edge_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager")
    )
):
    edge = db.query(RouteEdge).filter(
        RouteEdge.edge_id == edge_id
    ).first()

    if not edge:
        raise HTTPException(status_code=404, detail="Route edge not found")

    if not edge.is_blocked:
        raise HTTPException(status_code=400, detail="Route is already active")

    edge.is_blocked = False
    db.commit()

    return BlockEdgeResponse(
        edge_id=edge_id,
        is_blocked=False,
        message=f"Route edge {edge_id} unblocked. Route is now available again."
    )


# -------------------------------------------------
# MULTI-STOP ROUTE
# POST /routes/multi-stop
# Multiple stops ke liye optimal order plan karo
# Nearest Neighbor Heuristic use hota hai
# -------------------------------------------------
@router.post("/multi-stop", response_model=MultiStopResponse)
def multi_stop_route(
    data: MultiStopRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return plan_multi_stop_route(
            db=db,
            source_id=data.source_location_id,
            stop_ids=data.stop_location_ids,
            tenant_id=current_user.tenant_id
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Multi-stop planning failed.")
