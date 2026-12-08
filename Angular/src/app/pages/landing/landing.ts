// =============================================
// LANDING PAGE COMPONENT
// =============================================

import { Component } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-landing',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './landing.html',
  styleUrl: './landing.css'
})
export class LandingComponent {
  // Register dropdown open/close
  isRegisterDropdownOpen = false;

  features = [
    {
      icon: '🏭',
      title: 'Smart Warehouse Management',
      desc: 'Manage multiple warehouses with real-time inventory tracking and automated stock updates.'
    },
    {
      icon: '📦',
      title: 'Intelligent Inventory Control',
      desc: 'Never run out of stock. Get low-stock alerts and automated reservation system.'
    },
    {
      icon: '🛒',
      title: 'Order Fulfillment Engine',
      desc: 'Process orders with priority queuing, idempotency checks and full lifecycle tracking.'
    },
    {
      icon: '🗺️',
      title: 'Route Optimization',
      desc: 'Find the fastest delivery routes using our graph-based shortest path algorithm.'
    },
    {
      icon: '👥',
      title: 'Role-Based Access Control',
      desc: 'Separate dashboards for Admin, Warehouse Manager, Inventory Staff and Customers.'
    },
    {
      icon: '📊',
      title: 'Real-Time Analytics',
      desc: 'Live stats on orders, inventory levels, fulfillment tasks and warehouse performance.'
    }
  ];

  steps = [
    {
      number: '01',
      title: 'Register Your Organization',
      desc: 'Admin registers the organization and sets up the warehouse system in minutes.'
    },
    {
      number: '02',
      title: 'Add Your Team',
      desc: 'Admin creates accounts for Warehouse Managers, Inventory Staff and Fulfillment Staff.'
    },
    {
      number: '03',
      title: 'Start Managing Orders',
      desc: 'Customers place orders, staff fulfills them, routes are optimized automatically.'
    }
  ];

  toggleRegisterDropdown() {
    this.isRegisterDropdownOpen = !this.isRegisterDropdownOpen;
  }

  closeDropdown() {
    this.isRegisterDropdownOpen = false;
  }
}
