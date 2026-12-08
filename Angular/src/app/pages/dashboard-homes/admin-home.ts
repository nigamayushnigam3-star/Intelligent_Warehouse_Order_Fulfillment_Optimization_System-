// =============================================
// ADMIN DASHBOARD HOME
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-admin-home',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './admin-home.html',
  styleUrl: './dashboard-homes.css'
})
export class AdminHomeComponent implements OnInit {
  userName = '';

  stats = [
    { icon: '🏭', label: 'Warehouses',   value: '—', color: 'amber' },
    { icon: '👥', label: 'Staff Members', value: '—', color: 'blue'  },
    { icon: '📦', label: 'Products',      value: '—', color: 'green' },
    { icon: '🛒', label: 'Total Orders',  value: '—', color: 'purple'},
  ];

  quickActions = [
    { icon: '👤', label: 'Create Staff',     route: '/dashboard/staff',      desc: 'Add Warehouse Manager, Inventory or Fulfillment Staff' },
    { icon: '🏭', label: 'Manage Warehouses', route: '/dashboard/warehouses', desc: 'View and manage your warehouse locations' },
    { icon: '📦', label: 'View Products',     route: '/dashboard/products',   desc: 'Browse and manage product catalog' },
    { icon: '🛒', label: 'View Orders',       route: '/dashboard/orders',     desc: 'Monitor all customer orders' },
  ];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName = this.authService.getUserName();
  }
}
