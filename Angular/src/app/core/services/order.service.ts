// =============================================
// ORDER SERVICE
// =============================================
// Yeh service backend se baat karti hai.
// Token interceptor automatically lagega
// har request pe — kuch alag karne ki zaroorat nahi.
//
// Backend URLs:
//   POST /orders/              → order banao
//   GET  /orders/              → apne orders dekho
//   GET  /orders/{id}          → ek order ki detail
//   POST /orders/{id}/cancel   → order cancel karo
//   POST /reservations/reserve → stock lock karo
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

// ek order item ka structure
export interface OrderItem {
  product_id: number;
  quantity:   number;
}

// order banane ke liye jo data bhejna hai
export interface CreateOrderRequest {
  idempotency_key: string;   // unique key — duplicate orders rokti hai
  warehouse_id?:          number;
  delivery_location_id?:  number;   // existing customer location id
  customer_address?:      string;   // new address — auto-creates a route location
  items:                  OrderItem[];
  priority:               number;
}

// order response ka structure
export interface Order {
  order_id:        number;
  user_id:         number;
  warehouse_id:    number;
  status:          string;
  priority:        number;
  idempotency_key: string;
  created_at:      string;
}

// order detail — items aur events ke saath
export interface OrderDetail extends Order {
  items:  OrderItemDetail[];
  events: OrderEvent[];
}

export interface OrderItemDetail {
  order_item_id: number;
  product_id:    number;
  product_name:  string;   // product ka naam
  quantity:      number;
  unit_price:    number;
}

export interface OrderEvent {
  event_id:    number;
  event_type:  string;
  description: string;
  created_at:  string;
}

@Injectable({ providedIn: 'root' })
export class OrderService {

  // backend ka base URL
  private api = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  // -------------------------------------------------
  // Naya order banao
  // -------------------------------------------------
  createOrder(data: CreateOrderRequest): Observable<Order> {
    return this.http.post<Order>(`${this.api}/orders/`, data);
  }

  // -------------------------------------------------
  // Apne saare orders dekho
  // -------------------------------------------------
  getOrders(): Observable<Order[]> {
    return this.http.get<Order[]>(`${this.api}/orders/`);
  }

  // -------------------------------------------------
  // Ek order ki poori detail dekho
  // -------------------------------------------------
  getOrderDetail(orderId: number): Observable<OrderDetail> {
    return this.http.get<OrderDetail>(`${this.api}/orders/${orderId}`);
  }

  // -------------------------------------------------
  // Order cancel karo
  // -------------------------------------------------
  cancelOrder(orderId: number): Observable<Order> {
    return this.http.post<Order>(`${this.api}/orders/${orderId}/cancel`, {});
  }

  // Status update karo (Fulfillment Staff / Admin / WM)
  updateStatus(orderId: number, newStatus: string): Observable<Order> {
    return this.http.patch<Order>(`${this.api}/orders/${orderId}/status`, {
      status: newStatus
    });
  }

  // Stock reserve karo
  reserveStock(orderId: number, warehouseId: number): Observable<any> {
    return this.http.post(`${this.api}/reservations/reserve`, {
      order_id:     orderId,
      warehouse_id: warehouseId
    });
  }
}
