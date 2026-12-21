// =============================================
// PAYMENT SERVICE
// =============================================
// Backend se connected.
// APIs:
//   POST /payments/simulate        → Payment simulate
//   POST /payments/check-expiry    → Expired reservations release
//   POST /payments/set-expiry/{id} → Set expiry time
//   GET  /payments/order/{id}      → Payment history
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface PaymentResult {
  payment: {
    payment_id:            number;
    order_id:              number;
    amount:                number;
    status:                string;
    transaction_reference: string;
    created_at:            string;
  };
  order_status: string;
  message:      string;
  success:      boolean;
}

export interface ExpiryResult {
  checked: number;
  expired: number;
  message: string;
}

@Injectable({ providedIn: 'root' })
export class PaymentService {

  private api = 'http://localhost:8000/payments';

  constructor(private http: HttpClient) {}

  // Payment simulate karo (success / failure)
  simulate(orderId: number, result: 'success' | 'failure'): Observable<PaymentResult> {
    return this.http.post<PaymentResult>(`${this.api}/simulate`, {
      order_id: orderId,
      result
    });
  }

  // Expired reservations check + release
  checkExpiry(): Observable<ExpiryResult> {
    return this.http.post<ExpiryResult>(`${this.api}/check-expiry`, {});
  }

  // Set expiry on order reservation
  setExpiry(orderId: number, minutes: number): Observable<any> {
    return this.http.post(`${this.api}/set-expiry/${orderId}?minutes=${minutes}`, {});
  }

  // Order payment history
  getHistory(orderId: number): Observable<any[]> {
    return this.http.get<any[]>(`${this.api}/order/${orderId}`);
  }
}
