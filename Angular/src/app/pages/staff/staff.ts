// =============================================
// STAFF MANAGEMENT PAGE (Admin only)
// =============================================
// 3 tabs:
//   1. Warehouse Manager
//   2. Inventory Staff
//   3. Order Fulfillment Staff
//
// API: POST /admin/create-staff
// =============================================

import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-staff',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './staff.html',
  styleUrl:    './staff.css'
})
export class StaffComponent {

  // Currently selected tab index
  activeTab = 0;

  // Form fields — simple variables (not nested objects)
  name     = '';
  email    = '';
  password = '';

  // State
  isLoading      = false;
  errorMessage   = '';
  successMessage = '';

  // Tab definitions — sirf display ke liye
  tabs = [
    {
      role:        'Warehouse Manager',
      label:       'Warehouse Manager',
      icon:        '🏭',
      description: 'Can manage warehouses, view inventory and monitor orders.'
    },
    {
      role:        'Inventory Staff',
      label:       'Inventory Staff',
      icon:        '📦',
      description: 'Can view and update stock levels and inventory records.'
    },
    {
      role:        'Order Fulfillment Staff',
      label:       'Fulfillment Staff',
      icon:        '🚚',
      description: 'Can process orders, manage fulfillment tasks and pickups.'
    }
  ];

  constructor(
    private http: HttpClient,
    private authService: AuthService
  ) {}

  // Tab switch — form reset karo
  setTab(index: number): void {
    this.activeTab     = index;
    this.name          = '';
    this.email         = '';
    this.password      = '';
    this.errorMessage  = '';
    this.successMessage= '';
  }

  // Current tab ka role
  get currentRole(): string {
    return this.tabs[this.activeTab].role;
  }

  // Form submit
  onSubmit(): void {
    // Validation
    if (!this.name.trim()) {
      this.errorMessage = 'Please enter full name.';
      return;
    }
    if (!this.email.trim()) {
      this.errorMessage = 'Please enter email address.';
      return;
    }
    if (!this.password.trim()) {
      this.errorMessage = 'Please enter password.';
      return;
    }
    if (this.password.length < 8) {
      this.errorMessage = 'Password must be at least 8 characters.';
      return;
    }

    // Token check
    const token = this.authService.getToken();
    if (!token) {
      this.errorMessage = 'Session expired. Please login again.';
      return;
    }

    // State set
    this.isLoading      = true;
    this.errorMessage   = '';
    this.successMessage = '';

    const headers = { Authorization: `Bearer ${token}` };

    // API call
    this.http.post<any>(
      'http://localhost:8000/admin/create-staff',
      {
        name:      this.name.trim(),
        email:     this.email.trim(),
        password:  this.password,
        role_name: this.currentRole
      },
      { headers }
    ).subscribe({
      next: (res) => {
        // Success
        this.isLoading      = false;
        this.successMessage = `✅ ${this.currentRole} "${res.name}" registered successfully!`;
        // Form clear karo
        this.name     = '';
        this.email    = '';
        this.password = '';
      },
      error: (err) => {
        // Error
        this.isLoading = false;
        if (err.status === 400) {
          this.errorMessage = '❌ Email already registered. Try a different email.';
        } else if (err.status === 401) {
          this.errorMessage = '❌ Session expired. Please login again.';
        } else if (err.status === 403) {
          this.errorMessage = '❌ You do not have permission to create staff.';
        } else if (err.status === 404) {
          this.errorMessage = '❌ Role not found in database. Please seed roles.';
        } else if (err.status === 0) {
          this.errorMessage = '❌ Cannot connect to server. Is the backend running?';
        } else {
          this.errorMessage = `❌ Something went wrong (${err.status}). Please try again.`;
        }
      }
    });
  }
}
