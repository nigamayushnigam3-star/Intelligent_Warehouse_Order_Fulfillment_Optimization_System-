
import { Injectable } from '@angular/core';

export interface InventoryItem {
  inventory_id: number;
  product_name: string;
  warehouse_name: string;
  available_quantity: number;
  reserved_quantity: number;
}

@Injectable({
  providedIn: 'root'
})
export class InventoryService {
  private inventory: InventoryItem[] = [
    {
      inventory_id: 1,
      product_name: 'Laptop',
      warehouse_name: 'Delhi',
      available_quantity: 50,
      reserved_quantity: 10
    },
    {
      inventory_id: 2,
      product_name: 'Keyboard',
      warehouse_name: 'Noida',
      available_quantity: 100,
      reserved_quantity: 20
    },
    {
      inventory_id: 3,
      product_name: 'Mouse',
      warehouse_name: 'Delhi',
      available_quantity: 75,
      reserved_quantity: 15
    }
  ];

  getAll(): InventoryItem[] {
    return [...this.inventory];
  }

  add(item: InventoryItem): void {
    this.inventory.push(item);
  }

  update(updatedItem: InventoryItem): void {
    this.inventory = this.inventory.map(item =>
      item.inventory_id === updatedItem.inventory_id
        ? updatedItem
        : item
    );
  }

  delete(id: number): void {
    this.inventory = this.inventory.filter(
      item => item.inventory_id !== id
    );
  }
}
