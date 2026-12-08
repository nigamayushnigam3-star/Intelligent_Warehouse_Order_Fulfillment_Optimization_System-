// =============================================
// APP ROUTES
// =============================================
//
// /                        → Landing Page
// /register/admin          → Admin Register
// /register/customer       → Customer Register
// /login                   → Login (all roles)
// /dashboard               → Protected shell
//   /dashboard/admin-home       → Admin
//   /dashboard/customer-home    → Customer
//   /dashboard/warehouse-home   → Warehouse Manager
//   /dashboard/inventory-home   → Inventory Staff
//   /dashboard/fulfillment-home → Order Fulfillment Staff
//   /dashboard/warehouses       → Placeholder
//   /dashboard/products         → Placeholder
//   /dashboard/inventory        → Placeholder
//   /dashboard/orders           → Placeholder
//   /dashboard/staff            → Placeholder
// =============================================

import { Routes } from '@angular/router';

import { LandingComponent }           from './pages/landing/landing';
import { LoginComponent }             from './pages/login/login';
import { RegisterAdminComponent }     from './pages/register/register-admin';
import { RegisterCustomerComponent }  from './pages/register/register-customer';
import { DashboardComponent }         from './pages/dashboard/dashboard';
import { PlaceholderComponent }       from './pages/placeholder/placeholder';

import { StaffComponent }           from './pages/staff/staff';

import { AdminHomeComponent }       from './pages/dashboard-homes/admin-home';
import { CustomerHomeComponent }    from './pages/dashboard-homes/customer-home';
import { WarehouseHomeComponent }   from './pages/dashboard-homes/warehouse-home';
import { InventoryHomeComponent }   from './pages/dashboard-homes/inventory-home';
import { FulfillmentHomeComponent } from './pages/dashboard-homes/fulfillment-home';

import { authGuard } from './guards/auth.guard';

export const routes: Routes = [

  // Landing page
  {
    path: '',
    component: LandingComponent
  },

  // Register pages
  {
    path: 'register/admin',
    component: RegisterAdminComponent
  },
  {
    path: 'register/customer',
    component: RegisterCustomerComponent
  },

  // Login
  {
    path: 'login',
    component: LoginComponent
  },

  // Dashboard — protected, all child routes inside
  {
    path: 'dashboard',
    component: DashboardComponent,
    canActivate: [authGuard],
    children: [

      // Default redirect — guard will send to role home anyway
      { path: '', redirectTo: 'admin-home', pathMatch: 'full' },

      // Role-specific home pages
      { path: 'admin-home',       component: AdminHomeComponent       },
      { path: 'customer-home',    component: CustomerHomeComponent    },
      { path: 'warehouse-home',   component: WarehouseHomeComponent   },
      { path: 'inventory-home',   component: InventoryHomeComponent   },
      { path: 'fulfillment-home', component: FulfillmentHomeComponent },

      // Feature pages (placeholder until built in later tasks)
      { path: 'warehouses', component: PlaceholderComponent },
      { path: 'products',   component: PlaceholderComponent },
      { path: 'inventory',  component: PlaceholderComponent },
      { path: 'orders',     component: PlaceholderComponent },
      { path: 'staff',      component: StaffComponent },
    ]
  },

  // Any unknown URL → landing
  {
    path: '**',
    redirectTo: ''
  }

];
