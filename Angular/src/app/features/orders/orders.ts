// =============================================
// ORDERS COMPONENT
// =============================================
// 3 sections hain is page pe:
//   1. Place Order form   — naya order banao
//   2. Orders List        — apne saare orders
//   3. Order Detail       — ek order ki full detail
//                           + Reserve Stock button
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  OrderService,
  Order,
  OrderDetail,
  OrderItem
} from '../../core/services/order.service';

@Component({
  selector: 'app-orders',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './orders.html',
  styleUrl: './orders.scss'
})
export class Orders implements OnInit {

  // ---- Orders list ----
  orders: Order[]       = [];
  isLoadingList         = false;
  listError             = '';

  // ---- Place order form ----
  showForm              = false;
  warehouseId           = '';
  priority              = '0';
  // items — ek item ka ek row: product_id + quantity
  formItems: { product_id: string; quantity: string }[] = [
    { product_id: '', quantity: '' }
  ];
  isPlacing             = false;
  placeError            = '';
  placeSuccess          = '';

  // ---- Order detail ----
  selectedOrder: OrderDetail | null = null;
  isLoadingDetail       = false;
  detailError           = '';

  // ---- Reserve stock ----
  isReserving           = false;
  reserveMessage        = '';
  reserveError          = '';

  // ---- Cancel ----
  isCancelling          = false;
  cancelMessage         = '';

  constructor(private orderService: OrderService) {}

  ngOnInit(): void {
    this.loadOrders();
  }

  // -------------------------------------------------
  // Load all orders
  // -------------------------------------------------
  loadOrders(): void {
    this.isLoadingList = true;
    this.listError     = '';

    this.orderService.getOrders().subscribe({
      next: (data) => {
        this.orders        = data;
        this.isLoadingList = false;
      },
      error: () => {
        this.isLoadingList = false;
        this.listError     = 'Failed to load orders.';
      }
    });
  }

  // -------------------------------------------------
  // Form — add one more item row
  // -------------------------------------------------
  addItem(): void {
    this.formItems.push({ product_id: '', quantity: '' });
  }

  // Form — remove an item row
  removeItem(index: number): void {
    if (this.formItems.length > 1) {
      this.formItems.splice(index, 1);
    }
  }

  // -------------------------------------------------
  // Place Order
  // -------------------------------------------------
  placeOrder(): void {
    // Simple validation
    if (!this.warehouseId) {
      this.placeError = 'Please enter Warehouse ID.';
      return;
    }

    for (const item of this.formItems) {
      if (!item.product_id || !item.quantity) {
        this.placeError = 'Please fill all product fields.';
        return;
      }
    }

    this.isPlacing   = true;
    this.placeError  = '';
    this.placeSuccess = '';

    // Unique key banao — timestamp use karo
    const idempotency_key = `order_${Date.now()}`;

    this.orderService.createOrder({
      idempotency_key,
      warehouse_id: parseInt(this.warehouseId),
      priority:     parseInt(this.priority) || 0,
      items: this.formItems.map(i => ({
        product_id: parseInt(i.product_id),
        quantity:   parseInt(i.quantity)
      }))
    }).subscribe({
      next: (order) => {
        this.isPlacing    = false;
        this.placeSuccess = `Order #${order.order_id} placed successfully!`;
        this.showForm     = false;
        this.resetForm();
        this.loadOrders(); // list refresh karo
      },
      error: (err) => {
        this.isPlacing  = false;
        this.placeError = err.error?.detail ?? 'Failed to place order.';
      }
    });
  }

  // Reset form
  resetForm(): void {
    this.warehouseId = '';
    this.priority    = '0';
    this.formItems   = [{ product_id: '', quantity: '' }];
    this.placeError  = '';
  }

  // -------------------------------------------------
  // View order detail
  // -------------------------------------------------
  viewDetail(orderId: number): void {
    this.isLoadingDetail = true;
    this.detailError     = '';
    this.selectedOrder   = null;
    this.reserveMessage  = '';
    this.reserveError    = '';
    this.cancelMessage   = '';

    this.orderService.getOrderDetail(orderId).subscribe({
      next: (data) => {
        this.selectedOrder   = data;
        this.isLoadingDetail = false;
      },
      error: () => {
        this.isLoadingDetail = false;
        this.detailError     = 'Failed to load order detail.';
      }
    });
  }

  closeDetail(): void {
    this.selectedOrder = null;
  }

  // -------------------------------------------------
  // Reserve Stock
  // Jab order confirm ho jaaye — stock lock karo
  // -------------------------------------------------
  reserveStock(): void {
    if (!this.selectedOrder) return;

    this.isReserving    = true;
    this.reserveMessage = '';
    this.reserveError   = '';

    this.orderService.reserveStock(
      this.selectedOrder.order_id,
      this.selectedOrder.warehouse_id
    ).subscribe({
      next: (res) => {
        this.isReserving    = false;
        this.reserveMessage = res.message ?? 'Stock reserved successfully!';
      },
      error: (err) => {
        this.isReserving  = false;
        this.reserveError = err.error?.detail ?? 'Reservation failed.';
      }
    });
  }

  // -------------------------------------------------
  // Cancel Order
  // -------------------------------------------------
  cancelOrder(orderId: number): void {
    if (!confirm('Are you sure you want to cancel this order?')) return;

    this.isCancelling  = true;
    this.cancelMessage = '';

    this.orderService.cancelOrder(orderId).subscribe({
      next: () => {
        this.isCancelling  = false;
        this.cancelMessage = 'Order cancelled successfully.';
        this.selectedOrder = null;
        this.loadOrders();
      },
      error: (err) => {
        this.isCancelling  = false;
        this.cancelMessage = err.error?.detail ?? 'Cancel failed.';
      }
    });
  }

  // -------------------------------------------------
  // Status badge color helper
  // -------------------------------------------------
  getStatusClass(status: string): string {
    const map: Record<string, string> = {
      pending:    'status-pending',
      confirmed:  'status-confirmed',
      processing: 'status-processing',
      shipped:    'status-shipped',
      delivered:  'status-delivered',
      cancelled:  'status-cancelled'
    };
    return map[status] ?? 'status-pending';
  }
}
