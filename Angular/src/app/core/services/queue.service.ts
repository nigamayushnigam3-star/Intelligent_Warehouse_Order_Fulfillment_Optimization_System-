// =============================================
// QUEUE SERVICE
// =============================================
// Backend se connected.
// API:
//   GET   /queue/          → priority queue fetch karo
//   PATCH /queue/priority  → order ki priority update karo
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

// Single order in queue
export interface QueueItem {
  order_id:           number;
  status:             string;
  priority:           number;        // original priority
  effective_priority: number;        // priority after aging
  waiting_minutes:    number;        // kitni der se wait kar raha hai
  created_at:         string;
}

// Full queue response
export interface QueueResponse {
  total_orders: number;
  items:        QueueItem[];
}

@Injectable({ providedIn: 'root' })
export class QueueService {

  private api = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  // Priority queue fetch karo (sorted)
  getQueue(): Observable<QueueResponse> {
    return this.http.get<QueueResponse>(`${this.api}/queue/`);
  }

  // Order ki priority manually update karo
  updatePriority(orderId: number, newPriority: number): Observable<any> {
    return this.http.patch(`${this.api}/queue/priority`, {
      order_id:     orderId,
      new_priority: newPriority
    });
  }
}
