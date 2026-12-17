// =============================================
// WAREHOUSE SERVICE
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Warehouse {
  warehouse_id:   number;
  tenant_id:      number;
  warehouse_name: string;
  address:        string;
  status:         string;
  created_at:     string;
}

export interface CreateWarehouseRequest {
  warehouse_name: string;
  address:        string;
}

export interface UpdateWarehouseRequest {
  warehouse_name?: string;
  address?:        string;
  status?:         string;
}

@Injectable({ providedIn: 'root' })
export class WarehouseService {

  private api = 'http://localhost:8000/warehouses';

  constructor(private http: HttpClient) {}

  getAll(): Observable<Warehouse[]> {
    return this.http.get<Warehouse[]>(`${this.api}/`);
  }

  create(data: CreateWarehouseRequest): Observable<Warehouse> {
    return this.http.post<Warehouse>(`${this.api}/`, data);
  }

  update(id: number, data: UpdateWarehouseRequest): Observable<Warehouse> {
    return this.http.put<Warehouse>(`${this.api}/${id}`, data);
  }

  delete(id: number): Observable<any> {
    return this.http.delete(`${this.api}/${id}`);
  }
}
