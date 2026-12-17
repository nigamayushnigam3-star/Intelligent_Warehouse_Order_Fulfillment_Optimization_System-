// =============================================
// WAREHOUSE COMPONENT
// =============================================

import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { WarehouseService, Warehouse } from '../../core/services/warehouse.service';

@Component({
  selector: 'app-warehouse',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './warehouse.html',
  styleUrl: './warehouse.scss'
})
export class WarehouseComponent implements OnInit {

  warehouses:    Warehouse[] = [];
  isLoading      = false;
  errorMessage   = '';
  successMessage = '';

  // Form
  showForm    = false;
  isEditing   = false;
  editId      = 0;

  // Form fields
  name    = '';
  address = '';
  status  = 'active';

  constructor(
    private warehouseService: WarehouseService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.isLoading = true;
    this.warehouseService.getAll().subscribe({
      next: (data) => {
        this.warehouses = data;
        this.isLoading  = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isLoading    = false;
        this.errorMessage = err.error?.detail ?? 'Failed to load warehouses.';
        this.cdr.detectChanges();
      }
    });
  }

  openCreateForm(): void {
    this.showForm      = true;
    this.isEditing     = false;
    this.name          = '';
    this.address       = '';
    this.status        = 'active';
    this.errorMessage  = '';
    this.successMessage= '';
  }

  openEditForm(w: Warehouse): void {
    this.showForm      = true;
    this.isEditing     = true;
    this.editId        = w.warehouse_id;
    this.name          = w.warehouse_name;
    this.address       = w.address ?? '';
    this.status        = w.status;
    this.errorMessage  = '';
    this.successMessage= '';
  }

  closeForm(): void {
    this.showForm = false;
  }

  onSubmit(): void {
    if (!this.name.trim()) {
      this.errorMessage = 'Please enter warehouse name.';
      return;
    }

    this.errorMessage = '';

    if (this.isEditing) {
      this.warehouseService.update(this.editId, {
        warehouse_name: this.name,
        address:        this.address,
        status:         this.status
      }).subscribe({
        next: () => {
          this.successMessage = `✅ Warehouse updated successfully!`;
          this.closeForm();
          this.load();
          this.cdr.detectChanges();
        },
        error: (err) => {
          this.errorMessage = err.error?.detail ?? 'Update failed.';
          this.cdr.detectChanges();
        }
      });
    } else {
      this.warehouseService.create({
        warehouse_name: this.name,
        address:        this.address
      }).subscribe({
        next: (res) => {
          this.successMessage = `✅ Warehouse "${res.warehouse_name}" created!`;
          this.closeForm();
          this.load();
          this.cdr.detectChanges();
        },
        error: (err) => {
          this.errorMessage = err.error?.detail ?? 'Create failed.';
          this.cdr.detectChanges();
        }
      });
    }
  }

  onDelete(w: Warehouse): void {
    if (!confirm(`Delete warehouse "${w.warehouse_name}"?`)) return;

    this.warehouseService.delete(w.warehouse_id).subscribe({
      next: () => {
        this.successMessage = `✅ Warehouse deleted.`;
        this.load();
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.errorMessage = err.error?.detail ?? 'Delete failed.';
        this.cdr.detectChanges();
      }
    });
  }

  getStatusClass(status: string): string {
    return status === 'active' ? 'status-active' : 'status-inactive';
  }
}
