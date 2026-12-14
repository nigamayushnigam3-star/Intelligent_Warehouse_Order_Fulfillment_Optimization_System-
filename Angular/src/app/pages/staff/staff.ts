// =============================================
// STAFF MANAGEMENT PAGE (Admin only)
// =============================================
// 3 tabs:
//   1. Warehouse Manager
//   2. Inventory Staff
//   3. Order Fulfillment Staff
//
// API: POST /admin/create-staff
// Token automatically lagega interceptor se
// =============================================

import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';

// Ek staff form ka data structure
interface StaffForm {
  name:     string;
  email:    string;
  password: string;
}

// Ek tab ka structure
interface StaffTab {
  role:          string;   // backend ko jaata hai
  label:         string;   // tab pe dikhta hai
  icon:          string;
  description:   string;
  form:          StaffForm;
  isLoading:     boolean;
  errorMessage:  string;
  successMessage:string;
}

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

  // 3 tabs — har ek ka apna form aur state
  tabs: StaffTab[] = [
    {
      role:          'Warehouse Manager',
      label:         'Warehouse Manager',
      icon:          '🏭',
      description:   'Can manage warehouses, view inventory and monitor orders.',
      form:          { name: '', email: '', password: '' },
      isLoading:     false,
      errorMessage:  '',
      successMessage:''
    },
    {
      role:          'Inventory Staff',
      label:         'Inventory Staff',
      icon:          '📦',
      description:   'Can view and update stock levels and inventory records.',
      form:          { name: '', email: '', password: '' },
      isLoading:     false,
      errorMessage:  '',
      successMessage:''
    },
    {
      role:          'Order Fulfillment Staff',
      label:         'Fulfillment Staff',
      icon:          '🚚',
      description:   'Can process orders, manage fulfillment tasks and pickups.',
      form:          { name: '', email: '', password: '' },
      isLoading:     false,
      errorMessage:  '',
      successMessage:''
    }
  ];

  constructor(
    private http: HttpClient,
    private authService: AuthService
  ) {}

  // Tab switch
  setTab(index: number): void {
    this.activeTab = index;
  }

  // Form submit
  onSubmit(tab: StaffTab): void {
    // Validation
    if (!tab.form.name || !tab.form.email || !tab.form.password) {
      tab.errorMessage = 'Please fill in all fields.';
      return;
    }
    if (tab.form.password.length < 8) {
      tab.errorMessage = 'Password must be at least 8 characters.';
      return;
    }

    tab.isLoading     = true;
    tab.errorMessage  = '';
    tab.successMessage= '';

    // Token manually attach karo — safety ke liye
    const token = this.authService.getToken();
    if (!token) {
      tab.isLoading    = false;
      tab.errorMessage = 'Session expired. Please login again.';
      return;
    }

    const headers = { Authorization: `Bearer ${token}` };

    // POST /admin/create-staff
    this.http.post('http://localhost:8000/admin/create-staff', {
      name:      tab.form.name,
      email:     tab.form.email,
      password:  tab.form.password,
      role_name: tab.role
    }, { headers }).subscribe({
      next: (res: any) => {
        tab.isLoading      = false;
        tab.successMessage = `✅ ${tab.role} "${res.name}" created successfully!`;
        // Form reset
        tab.form = { name: '', email: '', password: '' };
      },
      error: (err) => {
        tab.isLoading = false;
        if (err.status === 400) {
          tab.errorMessage = 'Email already registered.';
        } else if (err.status === 401) {
          tab.errorMessage = 'Session expired. Please login again.';
        } else if (err.status === 403) {
          tab.errorMessage = 'You do not have permission to create staff.';
        } else if (err.status === 404) {
          tab.errorMessage = 'Role not found in database. Please seed roles first.';
        } else {
          tab.errorMessage = 'Something went wrong. Please try again.';
        }
      }
    });
  }
}
