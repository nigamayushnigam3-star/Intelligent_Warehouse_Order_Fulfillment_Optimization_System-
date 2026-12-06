
import { Routes } from '@angular/router';
import { MainLayout } from './layout/main-layout/main-layout';

export const routes: Routes = [
  {
    path: '',
    component: MainLayout,
    children: [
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
      }

    ]
  }
];
