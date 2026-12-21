// =============================================
// DASHBOARD SHELL COMPONENT (Updated)
// =============================================
// Main layout after login:
//   - Topbar (logo + user info + logout)
//   - Sidebar (role-aware nav links)
//   - <router-outlet> (pages load here)
// =============================================

import { Component, OnInit } from '@angular/core';
import { RouterOutlet, RouterLink, RouterLinkActive } from '@angular/router';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';

interface NavItem {
  label: string;
  icon: string;
  route: string;
  roles: string[]; // empty = visible to all
}

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive, CommonModule],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.css'
})
export class DashboardComponent implements OnInit {

  userName  = '';
  userRoles: string[] = [];
  homeRoute = '/dashboard/admin-home'; // default, overridden in ngOnInit

  private allNavItems: NavItem[] = [
    {
      label: 'Dashboard',
      icon:  '🏠',
      route: '/dashboard/admin-home',   // overridden per role below
      roles: []
    },
    {
      label: 'Warehouses',
      icon:  '🏭',
      route: '/dashboard/warehouses',
      roles: ['Admin', 'Warehouse Manager']
    },
    {
      label: 'Products',
      icon:  '📦',
      route: '/dashboard/products',
      roles: ['Admin', 'Warehouse Manager', 'Inventory Staff']
    },
    {
      label: 'Inventory',
      icon:  '📊',
      route: '/dashboard/inventory',
      roles: ['Admin', 'Warehouse Manager', 'Inventory Staff']
    },
    {
      label: 'Orders',
      icon:  '🛒',
      route: '/dashboard/orders',
      roles: ['Admin', 'Warehouse Manager', 'Order Fulfillment Staff', 'Customer']
    },
    {
      label: 'Allocation',
      icon:  '🏭',
      route: '/dashboard/allocation',
      roles: ['Admin', 'Warehouse Manager']
    },
    {
      label: 'Queue',
      icon:  '📋',
      route: '/dashboard/queue',
      roles: ['Admin', 'Warehouse Manager', 'Order Fulfillment Staff']
    },
    {
      label: 'Routes',
      icon:  '🗺️',
      route: '/dashboard/routes',
      roles: ['Admin', 'Warehouse Manager']
    },
    {
      label: 'Payments',
      icon:  '💳',
      route: '/dashboard/payment',
      roles: ['Admin', 'Warehouse Manager', 'Customer']
    },
    {
      label: 'Staff',
      icon:  '👥',
      route: '/dashboard/staff',
      roles: ['Admin']
    }
  ];

  visibleNavItems: NavItem[] = [];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName  = this.authService.getUserName();
    this.userRoles = this.authService.getUserRoles();

    // Set correct home route for this role
    this.homeRoute = this.authService.getDashboardRoute(this.userRoles);

    // Update the Dashboard nav item route to point to role's home
    this.allNavItems[0].route = this.homeRoute;

    // Filter sidebar items by role
    this.visibleNavItems = this.allNavItems.filter(item => {
      if (item.roles.length === 0) return true;
      return item.roles.some(r => this.userRoles.includes(r));
    });
  }

  onLogout(): void {
    this.authService.logout();
  }
}
