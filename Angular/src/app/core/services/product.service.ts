// =============================================
// PRODUCT SERVICE
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Product {
  product_id:   number;
  tenant_id:    number;
  sku:          string;
  product_name: string;
  description:  string;
  unit_price:   number;
  created_at:   string;
}

export interface CreateProductRequest {
  sku:          string;
  product_name: string;
  description:  string;
  unit_price:   number;
}

export interface UpdateProductRequest {
  product_name?: string;
  description?:  string;
  unit_price?:   number;
}

@Injectable({ providedIn: 'root' })
export class ProductService {

  private api = 'http://localhost:8000/products';

  constructor(private http: HttpClient) {}

  getAll(): Observable<Product[]> {
    return this.http.get<Product[]>(`${this.api}/`);
  }

  create(data: CreateProductRequest): Observable<Product> {
    return this.http.post<Product>(`${this.api}/`, data);
  }

  update(id: number, data: UpdateProductRequest): Observable<Product> {
    return this.http.put<Product>(`${this.api}/${id}`, data);
  }

  delete(id: number): Observable<any> {
    return this.http.delete(`${this.api}/${id}`);
  }
}
