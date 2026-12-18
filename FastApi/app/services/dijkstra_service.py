# =============================================
# DIJKSTRA SERVICE
# =============================================
# Weighted graph pe shortest path dhundhta hai.
#
# Algorithm steps (simple):
#   1. Start node ki distance = 0, baaki = infinity
#   2. Sabse chhoti distance wala node pick karo
#   3. Uske neighbors check karo
#   4. Agar shorter path mila → update karo
#   5. Repeat until destination mil jaaye
#
# Uses: heapq (min-heap) for efficiency
# =============================================

import heapq
from sqlalchemy.orm import Session
from app.models.location import Location
from app.models.route_edge import RouteEdge
from app.schemas.route import ShortestPathResponse, PathStep


def find_shortest_path(
    db: Session,
    source_id: int,
    dest_id: int,
    tenant_id: int
) -> ShortestPathResponse:
    """
    Dijkstra algorithm — source se destination tak
    shortest path find karo.
    """

    # -------------------------------------------
    # STEP 1: Source aur destination validate karo
    # -------------------------------------------
    source = db.query(Location).filter(
        Location.location_id == source_id,
        Location.tenant_id == tenant_id
    ).first()

    dest = db.query(Location).filter(
        Location.location_id == dest_id,
        Location.tenant_id == tenant_id
    ).first()

    if not source:
        raise ValueError(f"Source location {source_id} not found")
    if not dest:
        raise ValueError(f"Destination location {dest_id} not found")

    # Same location
    if source_id == dest_id:
        return ShortestPathResponse(
            source=source.location_name,
            destination=dest.location_name,
            total_distance=0.0,
            path=[PathStep(
                location_id=source_id,
                location_name=source.location_name,
                distance_from_prev=0.0
            )],
            found=True,
            message="Source and destination are the same."
        )

    # -------------------------------------------
    # STEP 2: Graph build karo DB se
    # Adjacency list: {node_id: [(neighbor_id, distance)]}
    # -------------------------------------------
    edges = db.query(RouteEdge).filter(
        RouteEdge.is_blocked == False
    ).all()

    # Location names cache
    all_locations = db.query(Location).filter(
        Location.tenant_id == tenant_id
    ).all()
    location_map = {loc.location_id: loc.location_name for loc in all_locations}

    # Adjacency list banao
    graph: dict[int, list[tuple[float, int]]] = {}
    for edge in edges:
        src = edge.source_location_id
        dst = edge.destination_location_id
        dist = float(edge.distance)

        if src not in graph:
            graph[src] = []
        graph[src].append((dist, dst))

    # -------------------------------------------
    # STEP 3: Dijkstra algorithm
    # -------------------------------------------

    # Distances dictionary — initially infinity
    distances: dict[int, float] = {loc_id: float('inf') for loc_id in location_map}
    distances[source_id] = 0.0

    # Previous node — path reconstruct karne ke liye
    previous: dict[int, int | None] = {loc_id: None for loc_id in location_map}

    # Min-heap: (distance, node_id)
    heap = [(0.0, source_id)]

    visited = set()

    while heap:
        # Sabse chhoti distance wala node nikalo
        current_dist, current_node = heapq.heappop(heap)

        # Already visited? Skip
        if current_node in visited:
            continue
        visited.add(current_node)

        # Destination mil gaya? Stop
        if current_node == dest_id:
            break

        # Neighbors check karo
        for edge_dist, neighbor in graph.get(current_node, []):
            new_dist = current_dist + edge_dist

            # Shorter path mila? Update karo
            if new_dist < distances.get(neighbor, float('inf')):
                distances[neighbor] = new_dist
                previous[neighbor] = current_node
                heapq.heappush(heap, (new_dist, neighbor))

    # -------------------------------------------
    # STEP 4: Path reconstruct karo
    # -------------------------------------------
    total_distance = distances.get(dest_id, float('inf'))

    # Path nahi mila
    if total_distance == float('inf'):
        return ShortestPathResponse(
            source=source.location_name,
            destination=dest.location_name,
            total_distance=0.0,
            path=[],
            found=False,
            message=(
                f"No route found from '{source.location_name}' "
                f"to '{dest.location_name}'. "
                f"Check if route edges exist and are not blocked."
            )
        )

    # Path trace karo destination se source tak
    path_ids = []
    node = dest_id
    while node is not None:
        path_ids.append(node)
        node = previous.get(node)
    path_ids.reverse()   # source → destination order

    # PathStep list banao
    path_steps = []
    for i, loc_id in enumerate(path_ids):
        if i == 0:
            dist_from_prev = 0.0
        else:
            prev_id = path_ids[i - 1]
            # Edge ki distance nikalo
            dist_from_prev = 0.0
            for edge in edges:
                if (edge.source_location_id == prev_id and
                        edge.destination_location_id == loc_id):
                    dist_from_prev = float(edge.distance)
                    break

        path_steps.append(PathStep(
            location_id=loc_id,
            location_name=location_map.get(loc_id, f"Location {loc_id}"),
            distance_from_prev=dist_from_prev
        ))

    return ShortestPathResponse(
        source=source.location_name,
        destination=dest.location_name,
        total_distance=round(total_distance, 2),
        path=path_steps,
        found=True,
        message=(
            f"Shortest path found: {len(path_steps)} stops, "
            f"{round(total_distance, 2)} km total."
        )
    )


def get_all_locations(db: Session, tenant_id: int):
    """Saari locations return karo."""
    return db.query(Location).filter(
        Location.tenant_id == tenant_id
    ).all()


def get_all_edges(db: Session):
    """Saare route edges return karo."""
    return db.query(RouteEdge).all()
