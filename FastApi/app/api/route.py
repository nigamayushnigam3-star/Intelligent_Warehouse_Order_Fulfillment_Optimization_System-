from fastapi import APIRouter, Depends, HTTPException, status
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
from app.services.geocoding_service import CITY_COORDS

router = APIRouter(
    prefix="/routes",
    tags=["Routes"]
)


# ------------------------------------------------------------------
# GET /routes/cities  — offline geocoding city list for frontend dropdown
# ------------------------------------------------------------------
@router.get("/cities")
def list_cities(current_user: User = Depends(get_current_user)):
    """
    Returns sorted list of all cities in the offline geocoding dictionary.
    Frontend uses this to populate the delivery address dropdown.
    No DB query needed — pure in-memory.
    """
    cities = sorted(
        [{"city": name.title(), "latitude": lat, "longitude": lng}
         for name, (lat, lng) in CITY_COORDS.items()],
        key=lambda x: x["city"]
    )
    return cities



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
            longitude=float(loc.longitude) if loc.longitude else None,
            is_hidden=loc.is_hidden
        )
        for loc in locations
    ]


# ------------------------------------------------------------------
# GET /routes/locations/hidden — all hidden locations (for restore panel)
# ------------------------------------------------------------------
@router.get("/locations/hidden", response_model=list[LocationResponse])
def list_hidden_locations(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Warehouse Manager"))
):
    """Returns all locations that have been manually hidden by admin."""
    hidden = db.query(Location).filter(
        Location.tenant_id == current_user.tenant_id,
        Location.is_hidden == True
    ).all()
    return [
        LocationResponse(
            location_id=loc.location_id,
            location_name=loc.location_name,
            location_type=loc.location_type,
            address=loc.address,
            latitude=float(loc.latitude) if loc.latitude else None,
            longitude=float(loc.longitude) if loc.longitude else None,
            is_hidden=True
        )
        for loc in hidden
    ]


# ------------------------------------------------------------------
# PATCH /routes/locations/{location_id}/hide — hide a location
# ------------------------------------------------------------------
@router.patch("/locations/{location_id}/hide", response_model=LocationResponse)
def hide_location(
    location_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Warehouse Manager"))
):
    """Hide a location from the route graph dropdowns."""
    loc = db.query(Location).filter(
        Location.location_id == location_id,
        Location.tenant_id   == current_user.tenant_id
    ).first()

    if not loc:
        raise HTTPException(status_code=404, detail="Location not found")
    if loc.is_hidden:
        raise HTTPException(status_code=400, detail="Location is already hidden")

    loc.is_hidden = True
    db.commit()
    db.refresh(loc)

    return LocationResponse(
        location_id=loc.location_id,
        location_name=loc.location_name,
        location_type=loc.location_type,
        address=loc.address,
        latitude=float(loc.latitude) if loc.latitude else None,
        longitude=float(loc.longitude) if loc.longitude else None,
        is_hidden=True
    )


# ------------------------------------------------------------------
# PATCH /routes/locations/{location_id}/restore — restore a hidden location
# ------------------------------------------------------------------
@router.patch("/locations/{location_id}/restore", response_model=LocationResponse)
def restore_location(
    location_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Warehouse Manager"))
):
    """Restore a previously hidden location."""
    loc = db.query(Location).filter(
        Location.location_id == location_id,
        Location.tenant_id   == current_user.tenant_id
    ).first()

    if not loc:
        raise HTTPException(status_code=404, detail="Location not found")
    if not loc.is_hidden:
        raise HTTPException(status_code=400, detail="Location is not hidden")

    loc.is_hidden = False
    db.commit()
    db.refresh(loc)

    return LocationResponse(
        location_id=loc.location_id,
        location_name=loc.location_name,
        location_type=loc.location_type,
        address=loc.address,
        latitude=float(loc.latitude) if loc.latitude else None,
        longitude=float(loc.longitude) if loc.longitude else None,
        is_hidden=False
    )



@router.get("/edges", response_model=list[RouteEdgeResponse])
def list_edges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    edges = get_all_edges(db, current_user.tenant_id)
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
