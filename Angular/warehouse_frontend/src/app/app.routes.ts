
import { Routes } from '@angular/router';
import { Inventory } from './features/inventory/inventory';

export const routes: Routes = [
  {
    path: 'inventory',
    component: Inventory
  },
  {
    path: '',
    redirectTo: 'inventory',
    pathMatch: 'full'
  }
];
