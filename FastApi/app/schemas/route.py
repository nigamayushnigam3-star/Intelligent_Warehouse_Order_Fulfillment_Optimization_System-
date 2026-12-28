# =============================================
# ROUTE SCHEMAS
# =============================================

from pydantic import BaseModel, Field
from typing import Optional


# Single location
class LocationResponse(BaseModel):
    location_id:   int
    location_name: str
    location_type: str
    address:       Optional[str] = None
    latitude:      Optional[float] = None
    longitude:     Optional[float] = None
    is_hidden:     bool = False


# Single route edge
class RouteEdgeResponse(BaseModel):
    edge_id:                 int
    source_location_id:      int
    destination_location_id: int
    distance:                float
    is_blocked:              bool


# Dijkstra request
class ShortestPathRequest(BaseModel):
    source_location_id:      int = Field(gt=0)
    destination_location_id: int = Field(gt=0)


# One step in the path
class PathStep(BaseModel):
    location_id:        int
    location_name:      str
    distance_from_prev: float   # kitni door previous location se


# Dijkstra result
class ShortestPathResponse(BaseModel):
    source:         str
    destination:    str
    total_distance: float
    path:           list[PathStep]
    found:          bool
    message:        str


# -----------------------------------------------
# BLOCK / UNBLOCK SCHEMAS
# -----------------------------------------------

# Block response
class BlockEdgeResponse(BaseModel):
    edge_id:    int
    is_blocked: bool
    message:    str


# -----------------------------------------------
# MULTI-STOP SCHEMAS
# -----------------------------------------------

# Multi-stop request
# Source se multiple stops visit karo
class MultiStopRequest(BaseModel):
    source_location_id: int = Field(gt=0)
    stop_location_ids:  list[int] = Field(min_length=1)


# One stop in multi-stop result
class MultiStopStep(BaseModel):
    stop_number:   int     # 1st stop, 2nd stop...
    location_id:   int
    location_name: str
    distance_from_prev: float
    cumulative_distance: float


# Full multi-stop result
class MultiStopResponse(BaseModel):
    source:         str
    total_stops:    int
    total_distance: float
    stops:          list[MultiStopStep]
    message:        str
