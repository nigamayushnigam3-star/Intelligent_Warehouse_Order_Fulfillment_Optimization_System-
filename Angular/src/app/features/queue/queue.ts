// =============================================
// QUEUE COMPONENT
// =============================================
// Admin / Warehouse Manager / Fulfillment Staff
// yeh page dekh sakte hain.
//
// Shows:
//   - All pending/confirmed orders
//   - Sorted by effective priority (aging applied)
//   - Waiting time for each order
//   - Option to manually bump priority
// =============================================

import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { QueueService, QueueItem } from '../../core/services/queue.service';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-queue',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './queue.html',
  styleUrl: './queue.scss'
})
export class QueueComponent implements OnInit {

  // Queue data
  items:       QueueItem[] = [];
  totalOrders  = 0;
  isLoading    = false;
  errorMessage = '';

  // Priority update
  editingOrderId: number | null = null;  // konsa order edit ho raha hai
  newPriority     = 0;
  updateMessage   = '';
  isUpdating      = false;

  constructor(
    private queueService: QueueService,
    private authService: AuthService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadQueue();
  }

  // Queue load karo
  loadQueue(): void {
    this.isLoading    = true;
    this.errorMessage = '';

    this.queueService.getQueue().subscribe({
      next: (data) => {
        this.items       = data.items;
        this.totalOrders = data.total_orders;
        this.isLoading   = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.isLoading    = false;
        this.errorMessage = 'Failed to load queue.';
        this.cdr.detectChanges();
      }
    });
  }

  // Edit priority button click
  startEdit(item: QueueItem): void {
    this.editingOrderId = item.order_id;
    this.newPriority    = item.priority;
    this.updateMessage  = '';
  }

  // Save new priority
  savePriority(orderId: number): void {
    this.isUpdating = true;

    const token = this.authService.getToken();
    if (!token) {
      this.updateMessage = 'Session expired. Please login again.';
      this.isUpdating    = false;
      return;
    }

    this.queueService.updatePriority(orderId, this.newPriority).subscribe({
      next: (res) => {
        this.isUpdating     = false;
        this.editingOrderId = null;
        this.updateMessage  = `✅ Order #${orderId} priority updated!`;
        this.cdr.detectChanges();
        this.loadQueue();
      },
      error: (err) => {
        this.isUpdating    = false;
        this.updateMessage = err.error?.detail ?? 'Update failed.';
        this.cdr.detectChanges();
      }
    });
  }

  cancelEdit(): void {
    this.editingOrderId = null;
    this.newPriority    = 0;
  }

  // Priority badge color
  getPriorityClass(priority: number): string {
    if (priority >= 10) return 'priority-high';
    if (priority >= 5)  return 'priority-medium';
    return 'priority-low';
  }

  // Waiting time label
  getWaitingLabel(minutes: number): string {
    if (minutes < 60)  return `${minutes}m`;
    const hours = Math.floor(minutes / 60);
    const mins  = minutes % 60;
    return mins > 0 ? `${hours}h ${mins}m` : `${hours}h`;
  }

  // Aging badge — agar aging ho rahi hai to dikhao
  hasAging(item: QueueItem): boolean {
    return item.effective_priority > item.priority;
  }
}
