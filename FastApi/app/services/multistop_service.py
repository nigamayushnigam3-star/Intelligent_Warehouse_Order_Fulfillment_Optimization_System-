# =============================================
# MULTI-STOP SERVICE
# =============================================
# Nearest Neighbor Heuristic — multiple stops
# ke liye optimal delivery order nikalta hai.
#
# Algorithm (simple):
#   1. Source se start karo
#   2. Remaining stops mein se nearest dhundho
#      (Dijkstra use karke)
#   3. Wahan jao, us stop ko visited mark karo
#   4. Repeat until sab stops cover ho jayein
#
# Example:
#   Source: Delhi WH
#   Stops:  [Customer A, Customer B, Customer C]
#
#   Step 1: Delhi → Customer C (35km) ← nearest
#   Step 2: Customer C → Customer B (40km)
#   Step 3: Customer B → Customer A (via shortest path)
#   Total: optimized route
# =============================================

from sqlalchemy.orm import Session
from app.models.location import Location
from app.schemas.route import MultiStopResponse, MultiStopStep
from app.services.dijkstra_service import find_shortest_path


def plan_multi_stop_route(
    db: Session,
    source_id: int,
    stop_ids: list[int],
    tenant_id: int
) -> MultiStopResponse:
    """
    Nearest Neighbor Heuristic se multi-stop route plan karo.
    """

    # Validate source
    source = db.query(Location).filter(
        Location.location_id == source_id,
        Location.tenant_id == tenant_id
    ).first()
    if not source:
        raise ValueError(f"Source location {source_id} not found")

    # Validate all stops
    for stop_id in stop_ids:
        stop = db.query(Location).filter(
            Location.location_id == stop_id,
            Location.tenant_id == tenant_id
        ).first()
        if not stop:
            raise ValueError(f"Stop location {stop_id} not found")

    # -----------------------------------------------
    # Nearest Neighbor Algorithm
    # -----------------------------------------------
    unvisited   = list(stop_ids)   # jo stops abhi visit nahi hue
    current_id  = source_id        # abhi kahan hain
    stops_result = []
    total_distance = 0.0
    stop_number  = 1

    while unvisited:
        best_stop_id   = None
        best_distance  = float('inf')
        best_path      = None

        # Sabse nearest unvisited stop dhundho
        for candidate_id in unvisited:
            result = find_shortest_path(
                db=db,
                source_id=current_id,
                dest_id=candidate_id,
                tenant_id=tenant_id
            )

            if result.found and result.total_distance < best_distance:
                best_distance = result.total_distance
                best_stop_id  = candidate_id
                best_path     = result

        # Koi reachable stop nahi mila
        if best_stop_id is None:
            # Remaining stops unreachable hain
            for unreachable_id in unvisited:
                loc = db.query(Location).filter(
                    Location.location_id == unreachable_id
                ).first()
                stops_result.append(MultiStopStep(
                    stop_number=stop_number,
                    location_id=unreachable_id,
                    location_name=loc.location_name if loc else f"Location {unreachable_id}",
                    distance_from_prev=0.0,
                    cumulative_distance=total_distance
                ))
                stop_number += 1
            break

        # Best stop ko visited mark karo
        total_distance += best_distance
        unvisited.remove(best_stop_id)

        # Location name nikalo
        dest_loc = db.query(Location).filter(
            Location.location_id == best_stop_id
        ).first()

        stops_result.append(MultiStopStep(
            stop_number=stop_number,
            location_id=best_stop_id,
            location_name=dest_loc.location_name if dest_loc else f"Location {best_stop_id}",
            distance_from_prev=round(best_distance, 2),
            cumulative_distance=round(total_distance, 2)
        ))

        # Next iteration mein yahan se start karo
        current_id  = best_stop_id
        stop_number += 1

    return MultiStopResponse(
        source=source.location_name,
        total_stops=len(stop_ids),
        total_distance=round(total_distance, 2),
        stops=stops_result,
        message=(
            f"Multi-stop route planned: {len(stop_ids)} stops, "
            f"{round(total_distance, 2)} km total using nearest neighbor heuristic."
        )
    )
