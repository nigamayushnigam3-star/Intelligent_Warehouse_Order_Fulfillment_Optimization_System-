// =============================================
// INVENTORY COMPONENT
// =============================================
// Real backend se connected.
// CRUD: List, Add Stock, Update, Delete
// =============================================

import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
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
export class Inventory implements OnInit {

  inventoryItems: InventoryItem[] = [];

  // Form state
  formVisible  = false;
  isEditing    = false;
  isLoading    = false;
  errorMessage = '';

  // Add stock form
  addForm = {
    warehouse_id: 0,
    product_id: 0,
    quantity: 0
  };

  // Edit form — sirf available_quantity change hogi
  editForm = {
    inventory_id: 0,
    available_quantity: 0
  };

  constructor(
    private inventoryService: InventoryService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadInventory();
  }

  // Summary stats
  get totalProducts(): number { return this.inventoryItems.length; }
  get totalAvailable(): number {
    return this.inventoryItems.reduce((sum, i) => sum + i.available_quantity, 0);
  }
  get totalReserved(): number {
    return this.inventoryItems.reduce((sum, i) => sum + i.reserved_quantity, 0);
  }

  // Backend se inventory load karo
  loadInventory(): void {
    this.isLoading = true;
    this.inventoryService.getAll().subscribe({
      next: (data) => {
        this.inventoryItems = data;
        this.isLoading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isLoading = false;
        this.errorMessage = 'Failed to load inventory. Please try again.';
        this.cdr.detectChanges();
      }
    });
  }

  // Add form open karo
  openAddForm(): void {
    this.isEditing   = false;
    this.formVisible = true;
    this.errorMessage = '';
    this.addForm = { warehouse_id: 0, product_id: 0, quantity: 0 };
  }

  // Edit form open karo
  openEditForm(item: InventoryItem): void {
    this.isEditing   = true;
    this.formVisible = true;
    this.errorMessage = '';
    this.editForm = {
      inventory_id: item.inventory_id,
      available_quantity: item.available_quantity
    };
  }

  // Form submit
  saveInventory(): void {
    if (this.isEditing) {
      // Stock update
      this.inventoryService.updateStock(
        this.editForm.inventory_id,
        { available_quantity: this.editForm.available_quantity }
      ).subscribe({
        next: () => {
          this.closeForm();
          this.loadInventory();
        },
        error: (err) => {
          this.errorMessage = err.error?.detail ?? 'Update failed.';
        }
      });

    } else {
      // Add stock
      this.inventoryService.addStock(this.addForm).subscribe({
        next: () => {
          this.closeForm();
          this.loadInventory();
        },
        error: (err) => {
          this.errorMessage = err.error?.detail ?? 'Failed to add stock.';
        }
      });
    }
  }

  // Delete
  deleteInventory(id: number): void {
    if (!window.confirm('Delete this inventory record?')) return;

    this.inventoryService.delete(id).subscribe({
      next: () => this.loadInventory(),
      error: (err) => {
        this.errorMessage = err.error?.detail ?? 'Delete failed.';
      }
    });
  }

  closeForm(): void {
    this.formVisible  = false;
    this.errorMessage = '';
  }
}
