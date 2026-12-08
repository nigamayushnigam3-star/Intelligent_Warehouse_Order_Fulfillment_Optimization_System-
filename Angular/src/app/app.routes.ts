
import { Routes } from '@angular/router';

import { LandingComponent } from './pages/landing/landing';
import { LoginComponent } from './pages/login/login';
import { RegisterAdminComponent } from './pages/register/register-admin';
import { RegisterCustomerComponent } from './pages/register/register-customer';
import { DashboardComponent } from './pages/dashboard/dashboard';
import { PlaceholderComponent } from './pages/placeholder/placeholder';
import { StaffComponent } from './pages/staff/staff';

import { AdminHomeComponent } from './pages/dashboard-homes/admin-home';
import { CustomerHomeComponent } from './pages/dashboard-homes/customer-home';
import { WarehouseHomeComponent } from './pages/dashboard-homes/warehouse-home';
import { InventoryHomeComponent } from './pages/dashboard-homes/inventory-home';
import { FulfillmentHomeComponent } from './pages/dashboard-homes/fulfillment-home';

import { authGuard } from './guards/auth.guard';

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
<<<<<<< HEAD
      { path: '', redirectTo: 'admin-home', pathMatch: 'full' },
      { path: 'admin-home', component: AdminHomeComponent },
      { path: 'customer-home', component: CustomerHomeComponent },
      { path: 'warehouse-home', component: WarehouseHomeComponent },
      { path: 'inventory-home', component: InventoryHomeComponent },
      { path: 'fulfillment-home', component: FulfillmentHomeComponent },
      { path: 'warehouses', component: PlaceholderComponent },
      { path: 'products', component: PlaceholderComponent },
=======
      {
        path: '',
        redirectTo: 'dashboard',
        pathMatch: 'full'
      },
      {
        path: 'dashboard',
        loadComponent: () =>
          import('./features/dashboard/dashboard').then(m => m.Dashboard)
      },
>>>>>>> c907e04 (Auto-sync: file changes)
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
<<<<<<< HEAD
      },
      { path: 'staff', component: StaffComponent }
=======
      }
>>>>>>> c907e04 (Auto-sync: file changes)
    ]
  },
  {
    path: '**',
    redirectTo: ''
  }
];
