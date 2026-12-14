// =============================================
// ADMIN REGISTER COMPONENT
// =============================================
// Fields: Name, Email, Password, Organization
// API: POST /auth/register/admin
// =============================================

import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-register-admin',
  standalone: true,
  imports: [FormsModule, CommonModule, RouterLink],
  templateUrl: './register-admin.html',
  styleUrl: './register.css'
})
export class RegisterAdminComponent {
  name              = '';
  email             = '';
  password          = '';
  organization_name = '';
  admin_key         = '';   // 6-digit secret key

  isLoading      = false;
  errorMessage   = '';
  successMessage = '';

  constructor(private http: HttpClient, private router: Router) {}

  onRegister(): void {
    // Validation
    if (!this.name || !this.email || !this.password || !this.organization_name || !this.admin_key) {
      this.errorMessage = 'Please fill in all fields including Admin Key.';
      return;
    }
    if (this.password.length < 8) {
      this.errorMessage = 'Password must be at least 8 characters.';
      return;
    }
    if (this.admin_key.length !== 6) {
      this.errorMessage = 'Admin Key must be exactly 6 digits.';
      return;
    }

    this.isLoading    = true;
    this.errorMessage = '';

    this.http.post('http://localhost:8000/auth/register/admin', {
      name:              this.name,
      email:             this.email,
      password:          this.password,
      organization_name: this.organization_name,
      admin_key:         this.admin_key
    }).subscribe({
      next: () => {
        this.isLoading      = false;
        this.successMessage = 'Admin registered successfully! Redirecting to login...';
        setTimeout(() => this.router.navigate(['/login']), 2000);
      },
      error: (err) => {
        this.isLoading = false;
        if (err.status === 400) {
          this.errorMessage = 'Email already registered.';
        } else if (err.status === 403) {
          this.errorMessage = 'Invalid Admin Key. You are not authorized to register as Admin.';
        } else if (err.status === 500) {
          this.errorMessage = 'Server error: Roles not seeded. Contact system admin.';
        } else {
          this.errorMessage = 'Something went wrong. Please try again.';
        }
      }
    });
  }
}
