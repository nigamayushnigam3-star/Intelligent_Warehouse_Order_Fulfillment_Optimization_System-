<<<<<<< HEAD
import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  InventoryItem,
  InventoryService
} from '../../core/services/inventory';

@Component({
  selector: 'app-inventory',
=======

import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { InventoryService, InventoryItem } from '../../core/services/inventory';

@Component({
  selector: 'app-inventory',
  standalone: true,
>>>>>>> c907e04 (Auto-sync: file changes)
  imports: [CommonModule, FormsModule],
  templateUrl: './inventory.html',
  styleUrl: './inventory.scss'
})
export class Inventory {
<<<<<<< HEAD

  private inventoryService = inject(InventoryService);

  inventoryItems: InventoryItem[] = this.inventoryService.getAll();
=======
  private inventoryService = inject(InventoryService);

  inventoryItems: InventoryItem[] = [];
>>>>>>> c907e04 (Auto-sync: file changes)

  formVisible = false;
  isEditing = false;

<<<<<<< HEAD
  formData: InventoryItem = this.getEmptyForm();
=======
  formData: InventoryItem = {
    inventory_id: 0,
    product_name: '',
    warehouse_name: '',
    available_quantity: 0,
    reserved_quantity: 0
  };

  constructor() {
    this.refreshInventory();
  }
>>>>>>> c907e04 (Auto-sync: file changes)

  get totalProducts(): number {
    return this.inventoryItems.length;
  }

  get totalAvailable(): number {
    return this.inventoryItems.reduce(
      (total, item) => total + item.available_quantity, 0
    );
  }

  get totalReserved(): number {
    return this.inventoryItems.reduce(
      (total, item) => total + item.reserved_quantity, 0
    );
  }

<<<<<<< HEAD
  getEmptyForm(): InventoryItem {
    return {
=======
  refreshInventory(): void {
    this.inventoryItems = this.inventoryService.getAll();
  }

  openAddForm(): void {
    this.isEditing = false;
    this.formData = {
>>>>>>> c907e04 (Auto-sync: file changes)
      inventory_id: 0,
      product_name: '',
      warehouse_name: '',
      available_quantity: 0,
      reserved_quantity: 0
    };
<<<<<<< HEAD
  }

  openAddForm(): void {
    this.isEditing = false;
    this.formData = this.getEmptyForm();
=======
>>>>>>> c907e04 (Auto-sync: file changes)
    this.formVisible = true;
  }

  openEditForm(item: InventoryItem): void {
    this.isEditing = true;
    this.formData = { ...item };
    this.formVisible = true;
  }

  saveInventory(): void {
<<<<<<< HEAD
    if (
      !this.formData.product_name.trim() ||
      !this.formData.warehouse_name.trim() ||
      this.formData.available_quantity < 0 ||
      this.formData.reserved_quantity < 0
    ) {
      return;
    }

    if (this.isEditing) {
      this.inventoryService.update(this.formData);
    } else {
      const newItem = {
        ...this.formData,
        inventory_id: Math.max(
          0,
          ...this.inventoryItems.map(item => item.inventory_id)
        ) + 1
      };

      this.inventoryService.add(newItem);
    }

    this.refreshInventory();
    this.formVisible = false;
  }

  deleteInventory(id: number): void {
    if (window.confirm('Are you sure you want to delete this inventory?')) {
=======
    if (this.isEditing) {
      this.inventoryService.update(this.formData);
    } else {
      const newId = this.inventoryItems.length
        ? Math.max(...this.inventoryItems.map(item => item.inventory_id)) + 1
        : 1;

      this.inventoryService.add({
        ...this.formData,
        inventory_id: newId
      });
    }

    this.refreshInventory();
    this.closeForm();
  }

  deleteInventory(id: number): void {
    if (confirm('Are you sure you want to delete this inventory?')) {
>>>>>>> c907e04 (Auto-sync: file changes)
      this.inventoryService.delete(id);
      this.refreshInventory();
    }
  }

  closeForm(): void {
    this.formVisible = false;
  }
<<<<<<< HEAD

  private refreshInventory(): void {
    this.inventoryItems = this.inventoryService.getAll();
  }
}
=======
}
>>>>>>> c907e04 (Auto-sync: file changes)
