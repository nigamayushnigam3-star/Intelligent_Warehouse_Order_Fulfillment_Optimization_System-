// =============================================
// PRODUCT COMPONENT
// =============================================

import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ProductService, Product } from '../../core/services/product.service';

@Component({
  selector: 'app-product',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './product.html',
  styleUrl: './product.scss'
})
export class ProductComponent implements OnInit {

  products:      Product[] = [];
  isLoading      = false;
  errorMessage   = '';
  successMessage = '';

  // Form state
  showForm  = false;
  isEditing = false;
  editId    = 0;

  // Form fields
  sku         = '';
  productName = '';
  description = '';
  unitPrice   = 0;

  constructor(
    private productService: ProductService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.isLoading = true;
    this.productService.getAll().subscribe({
      next: (data) => {
        this.products  = data;
        this.isLoading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isLoading    = false;
        this.errorMessage = err.error?.detail ?? 'Failed to load products.';
        this.cdr.detectChanges();
      }
    });
  }

  openCreateForm(): void {
    this.showForm       = true;
    this.isEditing      = false;
    this.sku            = '';
    this.productName    = '';
    this.description    = '';
    this.unitPrice      = 0;
    this.errorMessage   = '';
    this.successMessage = '';
  }

  openEditForm(p: Product): void {
    this.showForm       = true;
    this.isEditing      = true;
    this.editId         = p.product_id;
    this.sku            = p.sku;
    this.productName    = p.product_name;
    this.description    = p.description ?? '';
    this.unitPrice      = p.unit_price;
    this.errorMessage   = '';
    this.successMessage = '';
  }

  closeForm(): void {
    this.showForm = false;
  }

  onSubmit(): void {
    if (!this.sku.trim() || !this.productName.trim()) {
      this.errorMessage = 'SKU and Product Name are required.';
      return;
    }
    if (this.unitPrice < 0) {
      this.errorMessage = 'Unit price cannot be negative.';
      return;
    }

    this.errorMessage = '';

    if (this.isEditing) {
      this.productService.update(this.editId, {
        product_name: this.productName,
        description:  this.description,
        unit_price:   this.unitPrice
      }).subscribe({
        next: () => {
          this.successMessage = `✅ Product updated successfully!`;
          this.closeForm();
          this.load();
        },
        error: (err) => {
          this.errorMessage = err.error?.detail ?? 'Update failed.';
        }
      });
    } else {
      this.productService.create({
        sku:          this.sku,
        product_name: this.productName,
        description:  this.description,
        unit_price:   this.unitPrice
      }).subscribe({
        next: (res) => {
          this.successMessage = `✅ Product "${res.product_name}" created!`;
          this.closeForm();
          this.load();
        },
        error: (err) => {
          if (err.status === 400) {
            this.errorMessage = 'SKU already exists. Use a different SKU.';
          } else {
            this.errorMessage = err.error?.detail ?? 'Create failed.';
          }
        }
      });
    }
  }

  onDelete(p: Product): void {
    if (!confirm(`Delete product "${p.product_name}"?`)) return;

    this.productService.delete(p.product_id).subscribe({
      next: () => {
        this.successMessage = `✅ Product deleted.`;
        this.load();
      },
      error: (err) => {
        this.errorMessage = err.error?.detail ?? 'Delete failed.';
      }
    });
  }
}
