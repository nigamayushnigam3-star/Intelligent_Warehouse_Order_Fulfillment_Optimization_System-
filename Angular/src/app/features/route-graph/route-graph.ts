// =============================================
// ROUTE GRAPH COMPONENT
// =============================================
// SVG pe locations aur edges draw karta hai.
//
// Features:
//   - Nodes: warehouse(🏭), hub(🔵), customer(👤)
//   - Edges: lines with distance labels
//   - Blocked edges: red color
//   - Shortest path: highlighted in amber
//   - Block/Unblock edge button
// =============================================

import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  RouteService,
  RouteLocation,
  RouteEdge,
  ShortestPathResult,
  PathStep
} from '../../core/services/route.service';

// SVG node position
interface SvgNode {
  location:  RouteLocation;
  x:         number;
  y:         number;
  icon:      string;
  color:     string;
}

// SVG edge line
interface SvgEdge {
  edge:      RouteEdge;
  x1: number; y1: number;
  x2: number; y2: number;
  midX: number; midY: number;
  isPath:    boolean;   // part of shortest path?
  isBlocked: boolean;
}

@Component({
  selector: 'app-route-graph',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './route-graph.html',
  styleUrl: './route-graph.scss'
})
export class RouteGraphComponent implements OnInit {

  // Data from backend
  locations: RouteLocation[] = [];
  edges:     RouteEdge[]     = [];

  // SVG rendered nodes/edges
  svgNodes: SvgNode[] = [];
  svgEdges: SvgEdge[] = [];

  // SVG canvas size
  svgWidth  = 800;
  svgHeight = 500;

  // Shortest path form
  sourceId  = '';
  destId    = '';
  pathResult: ShortestPathResult | null = null;
  pathLocationIds: Set<number> = new Set();

  // State
  isLoading     = false;
  errorMessage  = '';
  successMessage = '';
  isSearching   = false;

  constructor(
    private routeService: RouteService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadGraph();
  }

  // Load locations + edges from backend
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
        this.errorMessage = 'Failed to load locations. Make sure you ran seed_locations.py';
        this.cdr.detectChanges();
      }
    });
  }

  // Build SVG positions for nodes and edges
  buildSvg(): void {
    // Fixed synthetic positions for our locations
    // These are designed to look like a proper graph
    const positionMap: Record<number, { x: number; y: number }> = {
      // tenant_id=1 original locations
      1: { x: 400, y: 80  },
      2: { x: 600, y: 220 },
      3: { x: 200, y: 220 },
      4: { x: 680, y: 380 },
      5: { x: 200, y: 380 },
      6: { x: 100, y: 380 },
      7: { x: 500, y: 380 },
      // tenant_id=19 (UP warehouses) locations
      8:  { x: 400, y: 80  },   // Lucknow Central
      9:  { x: 680, y: 180 },   // Gorakhpur Regional
      10: { x: 150, y: 180 },   // Kanpur Distribution
      11: { x: 600, y: 380 },   // Varanasi Logistics
      12: { x: 280, y: 320 },   // Prayagraj Smart
      13: { x: 400, y: 160 },   // Customer Zone Lucknow
      14: { x: 680, y: 440 },   // Customer Zone Varanasi
    };

    // Icon + color per location type
    const typeConfig: Record<string, { icon: string; color: string }> = {
      warehouse:     { icon: '🏭', color: '#F59E0B' },
      hub:           { icon: '🔵', color: '#3B82F6' },
      customer:      { icon: '👤', color: '#10B981' },
      routing_point: { icon: '📍', color: '#8B5CF6' },
    };

    // Build nodes
    this.svgNodes = this.locations.map(loc => {
      const pos = positionMap[loc.location_id] ?? {
        x: 100 + Math.random() * 600,
        y: 100 + Math.random() * 300
      };
      const cfg = typeConfig[loc.location_type] ?? { icon: '📍', color: '#94A3B8' };
      return {
        location: loc,
        x: pos.x,
        y: pos.y,
        icon:  cfg.icon,
        color: cfg.color
      };
    });

    // Node lookup
    const nodeMap: Record<number, SvgNode> = {};
    this.svgNodes.forEach(n => nodeMap[n.location.location_id] = n);

    // Build edges
    this.svgEdges = this.edges
      .filter(e => {
        // Show only one direction to avoid duplicate lines
        return e.source_location_id < e.destination_location_id;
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
          isPath:    false,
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

    this.isSearching   = true;
    this.errorMessage  = '';
    this.pathResult    = null;
    this.pathLocationIds = new Set();
    this.cdr.detectChanges();

    this.routeService.getShortestPath(src, dest).subscribe({
      next: (result) => {
        this.isSearching = false;
        this.pathResult  = result;

        if (result.found) {
          // Mark path location IDs
          result.path.forEach(step => this.pathLocationIds.add(step.location_id));

          // Highlight edges that are part of path
          const pathIds = result.path.map(s => s.location_id);
          this.svgEdges.forEach(se => {
            const srcInPath  = pathIds.includes(se.edge.source_location_id);
            const dstInPath  = pathIds.includes(se.edge.destination_location_id);
            se.isPath = srcInPath && dstInPath;
          });
        }
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isSearching  = false;
        this.errorMessage = err.error?.detail ?? 'Path finding failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // Block/Unblock an edge
  toggleBlock(edge: RouteEdge): void {
    const obs = edge.is_blocked
      ? this.routeService.unblockEdge(edge.edge_id)
      : this.routeService.blockEdge(edge.edge_id);

    obs.subscribe({
      next: (res) => {
        this.successMessage = res.message;
        this.loadGraph();   // reload graph
        this.cdr.detectChanges();
        setTimeout(() => { this.successMessage = ''; this.cdr.detectChanges(); }, 3000);
      },
      error: (err) => {
        this.errorMessage = err.error?.detail ?? 'Operation failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // Clear path highlight
  clearPath(): void {
    this.pathResult      = null;
    this.pathLocationIds = new Set();
    this.sourceId        = '';
    this.destId          = '';
    this.svgEdges.forEach(e => e.isPath = false);
    this.cdr.detectChanges();
  }

  // Check if node is in current path
  isNodeInPath(locationId: number): boolean {
    return this.pathLocationIds.has(locationId);
  }

  // Get edge color
  getEdgeColor(edge: SvgEdge): string {
    if (edge.isBlocked) return '#EF4444';    // red — blocked
    if (edge.isPath)    return '#F59E0B';    // amber — shortest path
    return '#475569';                         // gray — normal
  }

  // Get edge stroke width
  getEdgeWidth(edge: SvgEdge): number {
    if (edge.isPath) return 3;
    return 1.5;
  }

  // Location display name short
  shortName(name: string): string {
    return name.replace('Customer Zone ', 'Cust. ').replace(' Warehouse', ' WH');
  }
}
