// =============================================
// ALLOCATION SERVICE
// =============================================
// Backend se connected.
// API: POST /allocation/{order_id}
// Token interceptor automatically lagega.
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

// Single product allocation detail
export interface ProductAllocationDetail {
  product_id:         number;
  product_name:       string;
  required_quantity:  number;
  allocated_quantity: number;
  warehouse_id:       number;
  warehouse_name:     string;
  fulfilled:          boolean;
}

// Full allocation result from backend
export interface AllocationResult {
  order_id:             number;
  strategy_used:        string;   // "greedy_single" / "fallback_split"
  fully_allocated:      boolean;
  warehouses_used:      number;
  allocations:          ProductAllocationDetail[];
  unallocated_products: number[];
  message:              string;
}

@Injectable({ providedIn: 'root' })
export class AllocationService {

  private apiUrl = 'http://localhost:8000/allocation';

  constructor(private http: HttpClient) {}

  // Run allocation for an order
  allocate(orderId: number): Observable<AllocationResult> {
    return this.http.post<AllocationResult>(`${this.apiUrl}/${orderId}`, {});
  }
}
