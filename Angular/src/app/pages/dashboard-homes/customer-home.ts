// =============================================
// CUSTOMER DASHBOARD HOME
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-customer-home',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './customer-home.html',
  styleUrl: './dashboard-homes.css'
})
export class CustomerHomeComponent implements OnInit {
  userName = '';

  stats = [
    { icon: '🛒', label: 'Total Orders',    value: '—', color: 'amber'  },
    { icon: '⏳', label: 'Pending Orders',  value: '—', color: 'blue'   },
    { icon: '🚚', label: 'In Transit',      value: '—', color: 'purple' },
    { icon: '✅', label: 'Delivered',       value: '—', color: 'green'  },
  ];

  quickActions = [
    { icon: '🛒', label: 'Place New Order',  route: '/dashboard/orders', desc: 'Browse products and place a new order' },
    { icon: '📋', label: 'My Orders',        route: '/dashboard/orders', desc: 'View and track all your orders' },
  ];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName = this.authService.getUserName();
  }
}
