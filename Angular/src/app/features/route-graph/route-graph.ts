// =============================================
// ROUTE GRAPH COMPONENT
// =============================================

import { Component, OnInit, OnDestroy, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Subscription } from 'rxjs';
import {
  RouteService,
  RouteLocation,
  RouteEdge,
  ShortestPathResult
} from '../../core/services/route.service';
import { WebSocketService, WsOrderEvent } from '../../core/services/websocket.service';

// SVG node position
interface SvgNode {
  location: RouteLocation;
  x: number;
  y: number;
  icon: string;
  color: string;
}

// SVG edge line
interface SvgEdge {
  edge: RouteEdge;
  x1: number; y1: number;
  x2: number; y2: number;
  midX: number; midY: number;
  isPath: boolean;
  isBlocked: boolean;
}

@Component({
  selector: 'app-route-graph',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './route-graph.html',
  styleUrl: './route-graph.scss'
})
export class RouteGraphComponent implements OnInit, OnDestroy {

  // Data from backend
  locations:       RouteLocation[] = [];
  edges:           RouteEdge[]     = [];
  hiddenLocations: RouteLocation[] = [];   // locations that were manually hidden

  // SVG rendered nodes/edges
  svgNodes: SvgNode[] = [];
  svgEdges: SvgEdge[] = [];

  svgWidth  = 960;
  svgHeight = 600;

  // Shortest path form
  sourceId = '';
  destId   = '';
  pathResult: ShortestPathResult | null = null;
  pathLocationIds: Set<number> = new Set();

  // State
  isLoading      = false;
  isHideLoading  = false;   // spinner for hide/restore action
  errorMessage   = '';
  successMessage = '';
  isSearching    = false;
  showRestorePanel = false; // toggle the "restore hidden" panel

  private wsSub: Subscription | null = null;

  constructor(
    private routeService: RouteService,
    private wsService:    WebSocketService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadGraph();
    this.subscribeToOrderEvents();
  }

  ngOnDestroy(): void {
    this.wsSub?.unsubscribe();
  }

  // Auto-reload when order delivered/cancelled
  subscribeToOrderEvents(): void {
    this.wsSub = this.wsService.messages$.subscribe((event: WsOrderEvent) => {
      if (event.type === 'order_update' &&
          (event.status === 'delivered' || event.status === 'cancelled')) {
        this.routeService.getLocations().subscribe({
          next: (locs) => {
            this.locations = locs;
            this.buildSvg();
            this.cdr.detectChanges();
          }
        });
      }
    });
  }

  // Load locations + edges
  loadGraph(): void {
    this.isLoading = true;
    this.routeService.getLocations().subscribe({
      next: (locs) => {
        this.locations = locs;
        this.routeService.getEdges().subscribe({
          next: (edges) => {
            this.edges     = edges;
            this.isLoading = false;
            this.buildSvg();
            this.cdr.detectChanges();
          },
          error: () => {
            this.isLoading    = false;
            this.errorMessage = 'Failed to load route edges.';
            this.cdr.detectChanges();
          }
        });
      },
      error: () => {
        this.isLoading    = false;
        this.errorMessage = 'Failed to load locations.';
        this.cdr.detectChanges();
      }
    });
    // Also load hidden list
    this.loadHidden();
  }

  // Load hidden locations list
  loadHidden(): void {
    this.routeService.getHiddenLocations().subscribe({
      next: (locs) => {
        this.hiddenLocations = locs;
        this.cdr.detectChanges();
      },
      error: () => { this.hiddenLocations = []; }
    });
  }

  // Hide a location (remove ✕ button)
  hideLocation(loc: RouteLocation): void {
    this.isHideLoading = true;
    this.errorMessage  = '';
    this.routeService.hideLocation(loc.location_id).subscribe({
      next: () => {
        this.isHideLoading  = false;
        this.successMessage = `"${loc.location_name}" removed from route graph.`;
        this.loadGraph();   // reload visible + hidden lists
        this.cdr.detectChanges();
        setTimeout(() => { this.successMessage = ''; this.cdr.detectChanges(); }, 3000);
      },
      error: (err) => {
        this.isHideLoading = false;
        this.errorMessage  = err.error?.detail ?? 'Failed to remove location.';
        this.cdr.detectChanges();
      }
    });
  }

  // Restore a hidden location
  restoreLocation(loc: RouteLocation): void {
    this.isHideLoading = true;
    this.errorMessage  = '';
    this.routeService.restoreLocation(loc.location_id).subscribe({
      next: () => {
        this.isHideLoading  = false;
        this.successMessage = `"${loc.location_name}" restored to route graph.`;
        this.loadGraph();
        this.cdr.detectChanges();
        setTimeout(() => { this.successMessage = ''; this.cdr.detectChanges(); }, 3000);
      },
      error: (err) => {
        this.isHideLoading = false;
        this.errorMessage  = err.error?.detail ?? 'Failed to restore location.';
        this.cdr.detectChanges();
      }
    });
  }

  toggleRestorePanel(): void {
    this.showRestorePanel = !this.showRestorePanel;
    this.cdr.detectChanges();
  }

  // Build SVG
  buildSvg(): void {
    const svgW = this.svgWidth;
    const svgH = this.svgHeight;
    const pad  = 70;

    const typeConfig: Record<string, { icon: string; color: string }> = {
      warehouse:     { icon: '🏭', color: '#F59E0B' },
      hub:           { icon: '🔵', color: '#3B82F6' },
      customer:      { icon: '👤', color: '#10B981' },
      routing_point: { icon: '📍', color: '#8B5CF6' },
    };

    const withCoords = this.locations.filter(l => l.latitude != null && l.longitude != null);
    const noCoords   = this.locations.filter(l => l.latitude == null || l.longitude == null);

    let nodes: SvgNode[] = [];

    if (withCoords.length > 0) {
      const lats = withCoords.map(l => l.latitude!);
      const lngs = withCoords.map(l => l.longitude!);
      const minLat = Math.min(...lats), maxLat = Math.max(...lats);
      const minLng = Math.min(...lngs), maxLng = Math.max(...lngs);
      const latRange = maxLat - minLat || 1;
      const lngRange = maxLng - minLng || 1;

      const toX = (lng: number) => pad + ((lng - minLng) / lngRange) * (svgW - pad * 2);
      const toY = (lat: number) => pad + ((maxLat - lat) / latRange) * (svgH - pad * 2);

      nodes = withCoords.map(loc => {
        const cfg = typeConfig[loc.location_type] ?? { icon: '📍', color: '#94A3B8' };
        return {
          location: loc,
          x: Math.round(toX(loc.longitude!)),
          y: Math.round(toY(loc.latitude!)),
          icon: cfg.icon, color: cfg.color
        };
      });
    }

    noCoords.forEach((loc, i) => {
      const cfg = typeConfig[loc.location_type] ?? { icon: '📍', color: '#94A3B8' };
      const x = pad + (i + 1) * ((svgW - pad * 2) / (noCoords.length + 1));
      nodes.push({ location: loc, x: Math.round(x), y: svgH - pad, icon: cfg.icon, color: cfg.color });
    });

    this.svgNodes = nodes;

    const nodeMap: Record<number, SvgNode> = {};
    this.svgNodes.forEach(n => nodeMap[n.location.location_id] = n);

    const seen = new Set<string>();
    this.svgEdges = this.edges
      .filter(e => {
        const key = [
          Math.min(e.source_location_id, e.destination_location_id),
          Math.max(e.source_location_id, e.destination_location_id)
        ].join('-');
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      })
      .map(edge => {
        const src = nodeMap[edge.source_location_id];
        const dst = nodeMap[edge.destination_location_id];
        if (!src || !dst) return null!;
        return {
          edge,
          x1: src.x, y1: src.y,
          x2: dst.x, y2: dst.y,
          midX: (src.x + dst.x) / 2,
          midY: (src.y + dst.y) / 2,
          isPath: false,
          isBlocked: edge.is_blocked
        };
      })
      .filter(e => e !== null);
  }

  // Find shortest path
  findPath(): void {
    const src  = parseInt(this.sourceId);
    const dest = parseInt(this.destId);

    if (!src || !dest) {
      this.errorMessage = 'Please select source and destination.';
      this.cdr.detectChanges();
      return;
    }
    if (src === dest) {
      this.errorMessage = 'Source and destination cannot be same.';
      this.cdr.detectChanges();
      return;
    }

    this.isSearching      = true;
    this.errorMessage     = '';
    this.pathResult       = null;
    this.pathLocationIds  = new Set();
    this.cdr.detectChanges();

    this.routeService.getShortestPath(src, dest).subscribe({
      next: (result) => {
        this.isSearching = false;
        this.pathResult  = result;

        this.svgEdges.forEach(se => se.isPath = false);

        if (result.found && result.path.length > 1) {
          result.path.forEach(step => this.pathLocationIds.add(step.location_id));

          const pathEdgePairs = new Set<string>();
          for (let i = 0; i < result.path.length - 1; i++) {
            const a = result.path[i].location_id;
            const b = result.path[i + 1].location_id;
            pathEdgePairs.add(`${a}-${b}`);
            pathEdgePairs.add(`${b}-${a}`);
          }

          this.svgEdges.forEach(se => {
            const fwd = `${se.edge.source_location_id}-${se.edge.destination_location_id}`;
            const rev = `${se.edge.destination_location_id}-${se.edge.source_location_id}`;
            se.isPath = pathEdgePairs.has(fwd) || pathEdgePairs.has(rev);
          });
          this.svgEdges = [...this.svgEdges];
        }
        this.svgNodes = [...this.svgNodes];
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isSearching  = false;
        this.errorMessage = err.error?.detail ?? 'Path finding failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // Block/Unblock edge
  toggleBlock(edge: RouteEdge): void {
    const obs = edge.is_blocked
      ? this.routeService.unblockEdge(edge.edge_id)
      : this.routeService.blockEdge(edge.edge_id);

    obs.subscribe({
      next: (res) => {
        this.successMessage = res.message;
        this.loadGraph();
        this.cdr.detectChanges();
        setTimeout(() => { this.successMessage = ''; this.cdr.detectChanges(); }, 3000);
      },
      error: (err) => {
        this.errorMessage = err.error?.detail ?? 'Operation failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // Clear path
  clearPath(): void {
    this.pathResult      = null;
    this.pathLocationIds = new Set();
    this.sourceId        = '';
    this.destId          = '';
    this.errorMessage    = '';
    this.svgEdges.forEach(e => e.isPath = false);
    this.svgEdges = [...this.svgEdges];
    this.svgNodes = [...this.svgNodes];
    this.cdr.detectChanges();
  }

  isNodeInPath(locationId: number): boolean {
    return this.pathLocationIds.has(locationId);
  }

  getEdgeColor(edge: SvgEdge): string {
    if (edge.isBlocked) return '#EF4444';
    if (edge.isPath)    return '#F59E0B';
    return '#475569';
  }

  getEdgeWidth(edge: SvgEdge): number {
    return edge.isPath ? 3 : 1.5;
  }

  // Icon for location type in list
  typeIcon(type: string): string {
    return { warehouse: '🏭', hub: '🔵', customer: '👤', routing_point: '📍' }[type] ?? '📍';
  }

  shortName(name: string): string {
    return name
      .replace(' Warehouse', ' WH')
      .replace('Customer Zone ', 'CZ-')
      .replace('customerr - ', '')
      .replace('Admin1 - ', '')
      .substring(0, 14);
  }
}
