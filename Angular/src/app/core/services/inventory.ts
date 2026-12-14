// =============================================
// INVENTORY SERVICE
// =============================================
// Real backend se connected hai.
// API: http://localhost:8000/inventory/
// Token interceptor automatically lagega.
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

// Backend se aane wala inventory item ka shape
export interface InventoryItem {
  inventory_id: number;
  warehouse_id: number;
  warehouse_name: string;
  product_id: number;
  product_name: string;
  sku: string;
  available_quantity: number;
  reserved_quantity: number;
  updated_at?: string;
}

// Stock add karne ke liye
export interface AddStockRequest {
  warehouse_id: number;
  product_id: number;
  quantity: number;
}

// Stock update karne ke liye
export interface UpdateStockRequest {
  available_quantity: number;
}

@Injectable({ providedIn: 'root' })
export class InventoryService {

  private apiUrl = 'http://localhost:8000/inventory';

  constructor(private http: HttpClient) {}

  // Saara inventory lao
  getAll(): Observable<InventoryItem[]> {
    return this.http.get<InventoryItem[]>(`${this.apiUrl}/`);
  }

  // Ek warehouse ka inventory
  getByWarehouse(warehouseId: number): Observable<InventoryItem[]> {
    return this.http.get<InventoryItem[]>(`${this.apiUrl}/warehouse/${warehouseId}`);
  }

  // Stock add karo (naya row ya existing mein badhao)
  addStock(data: AddStockRequest): Observable<any> {
    return this.http.post(`${this.apiUrl}/`, data);
  }

  // Stock quantity update karo
  updateStock(inventoryId: number, data: UpdateStockRequest): Observable<any> {
    return this.http.put(`${this.apiUrl}/${inventoryId}`, data);
  }

  // Inventory row delete karo
  delete(inventoryId: number): Observable<any> {
    return this.http.delete(`${this.apiUrl}/${inventoryId}`);
  }
}
