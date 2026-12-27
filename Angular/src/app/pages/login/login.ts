// =============================================
// LOGIN COMPONENT (Updated)
// =============================================
// Role-based redirect after login:
//   Admin                   → /dashboard/admin-home
//   Customer                → /dashboard/customer-home
//   Warehouse Manager       → /dashboard/warehouse-home
//   Inventory Staff         → /dashboard/inventory-home
//   Order Fulfillment Staff → /dashboard/fulfillment-home
// =============================================

import { ChangeDetectorRef, Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, CommonModule, RouterLink],
  templateUrl: './login.html',
  styleUrl: './login.css'
})
export class LoginComponent implements OnInit {
  email    = '';
  password = '';

  isLoading    = false;
  errorMessage = '';

  constructor(
    private authService: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  // Page load hone pe fields saaf karo
  // Browser ka autocomplete/autofill rok deta hai
  ngOnInit(): void {
    this.email    = '';
    this.password = '';
    this.errorMessage = '';
  }

  onLogin(): void {
    if (!this.email || !this.password) {
      this.errorMessage = 'Please enter email and password.';
      return;
    }

    this.isLoading    = true;
    this.errorMessage = '';

    this.authService.login({ email: this.email, password: this.password })
      .subscribe({
        next: () => {
          // Role ke hisaab se redirect karo
          const roles = this.authService.getUserRoles();
          this.router.navigate([this.getRedirectRoute(roles)]);
        },
        error: (err) => {
          this.isLoading = false;
          if (err.status === 401) {
            this.errorMessage = 'Invalid email or password.';
          } else if (err.status === 403) {
            this.errorMessage = 'Your account is inactive. Contact admin.';
          } else {
            this.errorMessage = 'Something went wrong. Please try again.';
          }
          this.cdr.detectChanges();
        }
      });
  }

  // Role ke hisaab se dashboard route return karo
  private getRedirectRoute(roles: string[]): string {
    if (roles.includes('Admin'))                    return '/dashboard/admin-home';
    if (roles.includes('Warehouse Manager'))        return '/dashboard/warehouse-home';
    if (roles.includes('Inventory Staff'))          return '/dashboard/inventory-home';
    if (roles.includes('Order Fulfillment Staff'))  return '/dashboard/fulfillment-home';
    if (roles.includes('Customer'))                 return '/dashboard/customer-home';
    return '/dashboard/admin-home'; // fallback
  }
}
