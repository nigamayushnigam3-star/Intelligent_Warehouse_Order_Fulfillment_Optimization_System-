// =============================================
// ROUTE SERVICE
// =============================================
// Backend se locations, edges aur shortest path
// fetch karta hai.
//
// APIs:
//   GET  /routes/locations       → Saari locations
//   GET  /routes/edges           → Saare connections
//   POST /routes/shortest-path   → Dijkstra result
//   POST /routes/multi-stop      → Multi-stop result
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

// Location node
export interface RouteLocation {
  location_id:   number;
  location_name: string;
  location_type: string;   // warehouse / hub / customer / routing_point
  address:       string;
  latitude:      number;
  longitude:     number;
}

// Route edge (connection between 2 locations)
export interface RouteEdge {
  edge_id:                 number;
  source_location_id:      number;
  destination_location_id: number;
  distance:                number;
  is_blocked:              boolean;
}

// One step in shortest path
export interface PathStep {
  location_id:        number;
  location_name:      string;
  distance_from_prev: number;
}

// Shortest path result
export interface ShortestPathResult {
  source:         string;
  destination:    string;
  total_distance: number;
  path:           PathStep[];
  found:          boolean;
  message:        string;
}

// Multi-stop result
export interface MultiStopResult {
  source:         string;
  total_stops:    number;
  total_distance: number;
  stops:          any[];
  message:        string;
}

@Injectable({ providedIn: 'root' })
export class RouteService {

  private api = 'http://localhost:8000/routes';

  constructor(private http: HttpClient) {}

  getLocations(): Observable<RouteLocation[]> {
    return this.http.get<RouteLocation[]>(`${this.api}/locations`);
  }

  getEdges(): Observable<RouteEdge[]> {
    return this.http.get<RouteEdge[]>(`${this.api}/edges`);
  }

  getShortestPath(sourceId: number, destId: number): Observable<ShortestPathResult> {
    return this.http.post<ShortestPathResult>(`${this.api}/shortest-path`, {
      source_location_id:      sourceId,
      destination_location_id: destId
    });
  }

  blockEdge(edgeId: number): Observable<any> {
    return this.http.patch(`${this.api}/edges/${edgeId}/block`, {});
  }

  unblockEdge(edgeId: number): Observable<any> {
    return this.http.patch(`${this.api}/edges/${edgeId}/unblock`, {});
  }
}
