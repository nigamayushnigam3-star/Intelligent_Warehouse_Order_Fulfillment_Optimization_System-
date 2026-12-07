
import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  InventoryItem,
  InventoryService
} from '../../core/services/inventory';

@Component({
  selector: 'app-inventory',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './inventory.html',
  styleUrl: './inventory.scss'
})
export class Inventory {
  private inventoryService = inject(InventoryService);

  inventoryItems: InventoryItem[] = [];

  formVisible = false;
  isEditing = false;

  formData: InventoryItem = this.getEmptyForm();

  constructor() {
    this.refreshInventory();
  }

  get totalProducts(): number {
    return this.inventoryItems.length;
  }

  get totalAvailable(): number {
    return this.inventoryItems.reduce(
      (total, item) => total + item.available_quantity,
      0
    );
  }

  get totalReserved(): number {
    return this.inventoryItems.reduce(
      (total, item) => total + item.reserved_quantity,
      0
    );
  }

  private getEmptyForm(): InventoryItem {
    return {
      inventory_id: 0,
      product_name: '',
      warehouse_name: '',
      available_quantity: 0,
      reserved_quantity: 0
    };
  }

  private refreshInventory(): void {
    this.inventoryItems = this.inventoryService.getAll();
  }

  openAddForm(): void {
    this.isEditing = false;
    this.formData = this.getEmptyForm();
    this.formVisible = true;
  }

  openEditForm(item: InventoryItem): void {
    this.isEditing = true;
    this.formData = { ...item };
    this.formVisible = true;
  }

  saveInventory(): void {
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
      const newItem: InventoryItem = {
        ...this.formData,
        inventory_id: Math.max(
          0,
          ...this.inventoryItems.map(item => item.inventory_id)
        ) + 1
      };

      this.inventoryService.add(newItem);
    }

    this.refreshInventory();
    this.closeForm();
  }

  deleteInventory(id: number): void {
    if (window.confirm('Are you sure you want to delete this inventory?')) {
      this.inventoryService.delete(id);
      this.refreshInventory();
    }
  }

  closeForm(): void {
    this.formVisible = false;
  }
}
