// =============================================
// ALLOCATION COMPONENT
// =============================================
// Admin / Warehouse Manager use karega.
// Order ID enter karo → greedy allocation run karo
// Result mein dikhega:
//   - Strategy used (greedy_single / fallback_split)
//   - Har product kahan se allocate hua
//   - Fully / partially allocated
// =============================================

import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  AllocationService,
  AllocationResult
} from '../../core/services/allocation.service';

@Component({
  selector: 'app-allocation',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './allocation.html',
  styleUrl: './allocation.scss'
})
export class AllocationComponent {

  // Input
  orderId      = '';

  // State
  isLoading    = false;
  errorMessage = '';

  // Result
  result: AllocationResult | null = null;

  constructor(private allocationService: AllocationService) {}

  // Run allocation
  onAllocate(): void {
    const id = parseInt(this.orderId, 10);

    if (!this.orderId || isNaN(id) || id <= 0) {
      this.errorMessage = 'Please enter a valid Order ID.';
      return;
    }

    this.isLoading    = true;
    this.errorMessage = '';
    this.result       = null;

    this.allocationService.allocate(id).subscribe({
      next: (data) => {
        this.isLoading = false;
        this.result    = data;
      },
      error: (err) => {
        this.isLoading    = false;
        this.errorMessage = err.error?.detail ?? 'Allocation failed. Please try again.';
      }
    });
  }

  // Clear result
  onClear(): void {
    this.result       = null;
    this.orderId      = '';
    this.errorMessage = '';
  }

  // Strategy badge text
  getStrategyLabel(strategy: string): string {
    if (strategy === 'greedy_single') return '⚡ Greedy Single Warehouse';
    if (strategy === 'fallback_split') return '🔀 Fallback Split';
    return strategy;
  }
}
