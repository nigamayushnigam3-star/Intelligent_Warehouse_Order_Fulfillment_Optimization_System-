
import { Routes } from '@angular/router';
import { authGuard, roleGuard } from './guards/auth.guard';

import { LandingComponent } from './pages/landing/landing';
import { LoginComponent } from './pages/login/login';
import { RegisterAdminComponent } from './pages/register/register-admin';
import { RegisterCustomerComponent } from './pages/register/register-customer';
import { DashboardComponent } from './pages/dashboard/dashboard';
import { StaffComponent } from './pages/staff/staff';

import { AdminHomeComponent } from './pages/dashboard-homes/admin-home';
import { CustomerHomeComponent } from './pages/dashboard-homes/customer-home';
import { WarehouseHomeComponent } from './pages/dashboard-homes/warehouse-home';
import { InventoryHomeComponent } from './pages/dashboard-homes/inventory-home';
import { FulfillmentHomeComponent } from './pages/dashboard-homes/fulfillment-home';

export const routes: Routes = [
  {
    path: '',
    component: LandingComponent
  },
  {
    path: 'register/admin',
    component: RegisterAdminComponent
  },
  {
    path: 'register/customer',
    component: RegisterCustomerComponent
  },
  {
    path: 'login',
    component: LoginComponent
  },
  {
    path: 'dashboard',
    component: DashboardComponent,
    canActivate: [authGuard],
    children: [
      { path: '', redirectTo: 'admin-home', pathMatch: 'full' },

      {
        path: 'admin-home',
        component: AdminHomeComponent,
        canActivate: [roleGuard],
        data: { roles: ['Admin'] }
      },

      { path: 'customer-home', component: CustomerHomeComponent },
      { path: 'warehouse-home', component: WarehouseHomeComponent },
      { path: 'inventory-home', component: InventoryHomeComponent },
      { path: 'fulfillment-home', component: FulfillmentHomeComponent },

      {
        path: 'warehouses',
        loadComponent: () =>
          import('./features/warehouse/warehouse').then(m => m.WarehouseComponent)
      },
      {
        path: 'products',
        loadComponent: () =>
          import('./features/product/product').then(m => m.ProductComponent)
      },
      { path: 'staff', component: StaffComponent },

      {
        path: 'inventory',
        loadComponent: () =>
          import('./features/inventory/inventory').then(m => m.Inventory)
      },
      {
        path: 'orders',
        loadComponent: () =>
          import('./features/orders/orders').then(m => m.Orders)
      },
      {
        path: 'fulfillment',
        loadComponent: () =>
          import('./features/fulfillment/fulfillment').then(m => m.Fulfillment)
      },
      {
        path: 'allocation',
        loadComponent: () =>
          import('./features/allocation/allocation').then(m => m.AllocationComponent)
      },
      {
        path: 'queue',
        loadComponent: () =>
          import('./features/queue/queue').then(m => m.QueueComponent)
      },
      {
        path: 'routes',
        loadComponent: () =>
          import('./features/route-graph/route-graph').then(m => m.RouteGraphComponent)
      },
      {
        path: 'payment',
        loadComponent: () =>
          import('./features/payment/payment').then(m => m.PaymentComponent)
      }
    ]
  },
  {
    path: '**',
    redirectTo: ''
  }
];
