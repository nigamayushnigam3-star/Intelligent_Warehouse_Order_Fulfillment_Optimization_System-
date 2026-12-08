// =============================================
// INVENTORY STAFF DASHBOARD HOME
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-inventory-home',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './inventory-home.html',
  styleUrl: './dashboard-homes.css'
})
export class InventoryHomeComponent implements OnInit {
  userName = '';

  stats = [
    { icon: '📦', label: 'Total Products',    value: '—', color: 'amber'  },
    { icon: '⚠️', label: 'Low Stock Items',   value: '—', color: 'red'    },
    { icon: '✅', label: 'In Stock',          value: '—', color: 'green'  },
    { icon: '🔄', label: 'Pending Updates',   value: '—', color: 'blue'   },
  ];

  quickActions = [
    { icon: '📊', label: 'View Inventory', route: '/dashboard/inventory', desc: 'Check and update current stock levels'    },
    { icon: '📦', label: 'Products',       route: '/dashboard/products',  desc: 'Browse the full product catalog'         },
  ];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName = this.authService.getUserName();
  }
}
