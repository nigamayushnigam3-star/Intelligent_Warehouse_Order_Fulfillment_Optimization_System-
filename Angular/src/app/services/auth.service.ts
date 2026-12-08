// =============================================
// AUTH SERVICE (Updated)
// =============================================
// Login ke baad role check karke redirect karta hai
// =============================================

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { tap } from 'rxjs/operators';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user_id: number;
  name: string;
  email: string;
  roles: string[];
}

export interface CurrentUser {
  user_id: number;
  name: string;
  email: string;
  roles: string[];
}

@Injectable({ providedIn: 'root' })
export class AuthService {

  private apiUrl = 'http://localhost:8000';

  constructor(private http: HttpClient, private router: Router) {}

  // -------------------------------------------------
  // LOGIN — token + user save, role-based redirect
  // -------------------------------------------------
  login(credentials: LoginRequest) {
    return this.http
      .post<LoginResponse>(`${this.apiUrl}/auth/login`, credentials)
      .pipe(
        tap(response => {
          localStorage.setItem('token', response.access_token);
          const user: CurrentUser = {
            user_id: response.user_id,
            name:    response.name,
            email:   response.email,
            roles:   response.roles
          };
          localStorage.setItem('user', JSON.stringify(user));
        })
      );
  }

  // -------------------------------------------------
  // ROLE-BASED REDIRECT
  // Login ke baad call karo — role dekh ke sahi
  // dashboard pe bhejta hai
  // -------------------------------------------------
  redirectToDashboard(): void {
    const roles = this.getUserRoles();
    this.router.navigate([this.getDashboardRoute(roles)]);
  }

  getDashboardRoute(roles: string[]): string {
    if (roles.includes('Admin'))                   return '/dashboard/admin-home';
    if (roles.includes('Warehouse Manager'))       return '/dashboard/warehouse-home';
    if (roles.includes('Inventory Staff'))         return '/dashboard/inventory-home';
    if (roles.includes('Order Fulfillment Staff')) return '/dashboard/fulfillment-home';
    if (roles.includes('Customer'))                return '/dashboard/customer-home';
    return '/dashboard/admin-home';
  }

  // -------------------------------------------------
  // LOGOUT
  // -------------------------------------------------
  logout(): void {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    this.router.navigate(['/login']);
  }

  // -------------------------------------------------
  // HELPERS
  // -------------------------------------------------
  getToken(): string | null       { return localStorage.getItem('token'); }
  isLoggedIn(): boolean           { return this.getToken() !== null; }
  getUserName(): string           { return this.getCurrentUser()?.name ?? 'User'; }
  getUserRoles(): string[]        { return this.getCurrentUser()?.roles ?? []; }
  hasRole(role: string): boolean  { return this.getUserRoles().includes(role); }

  getCurrentUser(): CurrentUser | null {
    const str = localStorage.getItem('user');
    if (!str) return null;
    return JSON.parse(str) as CurrentUser;
  }
}
