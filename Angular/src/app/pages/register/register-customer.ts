// =============================================
// CUSTOMER REGISTER COMPONENT
// =============================================
// Fields: Name, Email, Password
// API: POST /auth/register/customer
// =============================================

import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-register-customer',
  standalone: true,
  imports: [FormsModule, CommonModule, RouterLink],
  templateUrl: './register-customer.html',
  styleUrl: './register.css'
})
export class RegisterCustomerComponent {
  name     = '';
  email    = '';
  password = '';

  isLoading      = false;
  errorMessage   = '';
  successMessage = '';

  constructor(private http: HttpClient, private router: Router) {}

  onRegister(): void {
    if (!this.name || !this.email || !this.password) {
      this.errorMessage = 'Please fill in all fields.';
      return;
    }
    if (this.password.length < 8) {
      this.errorMessage = 'Password must be at least 8 characters.';
      return;
    }

    this.isLoading    = true;
    this.errorMessage = '';

    this.http.post('http://localhost:8000/auth/register/customer', {
      name: this.name,
      email: this.email,
      password: this.password
    }).subscribe({
      next: () => {
        this.isLoading      = false;
        this.successMessage = 'Account created successfully! Redirecting to login...';
        setTimeout(() => this.router.navigate(['/login']), 2000);
      },
      error: (err) => {
        this.isLoading = false;
        if (err.status === 400) {
          this.errorMessage = 'Email already registered.';
        } else {
          this.errorMessage = 'Something went wrong. Please try again.';
        }
      }
    });
  }
}
