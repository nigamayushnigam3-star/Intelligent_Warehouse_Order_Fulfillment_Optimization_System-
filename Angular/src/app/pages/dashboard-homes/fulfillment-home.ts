// =============================================
// ORDER FULFILLMENT STAFF DASHBOARD HOME
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-fulfillment-home',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './fulfillment-home.html',
  styleUrl: './dashboard-homes.css'
})
export class FulfillmentHomeComponent implements OnInit {
  userName = '';

  stats = [
    { icon: '📋', label: 'Assigned Tasks',    value: '—', color: 'amber'  },
    { icon: '⏳', label: 'Pending Pickups',   value: '—', color: 'blue'   },
    { icon: '📦', label: 'Packed Today',      value: '—', color: 'purple' },
    { icon: '✅', label: 'Completed Today',   value: '—', color: 'green'  },
  ];

  quickActions = [
    { icon: '📋', label: 'My Tasks',    route: '/dashboard/orders', desc: 'View and process your assigned fulfillment tasks' },
    { icon: '🛒', label: 'All Orders',  route: '/dashboard/orders', desc: 'Browse all orders and their current status'       },
  ];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName = this.authService.getUserName();
  }
}
