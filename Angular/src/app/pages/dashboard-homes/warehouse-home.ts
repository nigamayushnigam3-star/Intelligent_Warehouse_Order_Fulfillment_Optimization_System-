// =============================================
// WAREHOUSE MANAGER DASHBOARD HOME
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-warehouse-home',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './warehouse-home.html',
  styleUrl: './dashboard-homes.css'
})
export class WarehouseHomeComponent implements OnInit {
  userName = '';

  stats = [
    { icon: '🏭', label: 'My Warehouses',    value: '—', color: 'amber'  },
    { icon: '📦', label: 'Total Products',   value: '—', color: 'blue'   },
    { icon: '⚠️', label: 'Low Stock Alerts', value: '—', color: 'red'    },
    { icon: '🛒', label: 'Pending Orders',   value: '—', color: 'purple' },
  ];

  quickActions = [
    { icon: '🏭', label: 'My Warehouses',  route: '/dashboard/warehouses', desc: 'View warehouse status and details'       },
    { icon: '📊', label: 'Inventory',      route: '/dashboard/inventory',  desc: 'Check stock levels across warehouses'   },
    { icon: '📦', label: 'Products',       route: '/dashboard/products',   desc: 'Manage product catalog'                 },
    { icon: '🛒', label: 'Orders',         route: '/dashboard/orders',     desc: 'Monitor incoming and active orders'     },
  ];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName = this.authService.getUserName();
  }
}
