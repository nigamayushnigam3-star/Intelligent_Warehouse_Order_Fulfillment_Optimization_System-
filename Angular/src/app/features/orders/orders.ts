// =============================================
// ORDERS COMPONENT (Fixed + WebSocket)
// =============================================

import { Component, OnInit, OnDestroy, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Subscription } from 'rxjs';
import {
  OrderService,
  Order,
  OrderDetail
} from '../../core/services/order.service';
import { WebSocketService, WsOrderEvent } from '../../core/services/websocket.service';
import { PaymentService } from '../../core/services/payment.service';

@Component({
  selector: 'app-orders',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './orders.html',
  styleUrl: './orders.scss'
})
export class Orders implements OnInit, OnDestroy {

  // Orders list
  orders:        Order[] = [];
  isLoadingList  = false;
  listError      = '';

  // Place order form
  showForm    = false;
  warehouseId = '';
  priority    = '0';
  formItems: { product_id: string; quantity: string }[] = [
    { product_id: '', quantity: '' }
  ];
  isPlacing     = false;
  placeError    = '';
  placeSuccess  = '';

  // Order detail panel
  selectedOrder:   OrderDetail | null = null;
  isLoadingDetail  = false;
  detailError      = '';

  // Reserve stock
  isReserving     = false;
  reserveMessage  = '';
  reserveError    = '';

  // Cancel
  isCancelling   = false;
  cancelMessage  = '';

  // Pay Now
  isPaying    = false;
  payMessage  = '';
  payError    = '';

  // WebSocket
  wsConnected   = false;
  wsNotification = '';   // live notification message
  private wsSub: Subscription | null = null;

  // ChangeDetectorRef — Angular ko manually update trigger karne ke liye
  constructor(
    private orderService: OrderService,
    private wsService: WebSocketService,
    private paymentService: PaymentService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadOrders();
    this.connectWebSocket();
  }

  // WebSocket connect karo — real-time updates
  connectWebSocket(): void {
    // Connection status track karo
    this.wsService.connected$.subscribe(status => {
      this.wsConnected = status;
      this.cdr.detectChanges();
    });

    // Order events sunno
    this.wsSub = this.wsService.messages$.subscribe((event: WsOrderEvent) => {
      if (event.type === 'order_update') {
        // Live notification dikhao
        this.wsNotification = `🔔 Order #${event.order_id} → ${event.status}`;
        this.cdr.detectChanges();

        // Orders list refresh karo
        this.loadOrders();

        // Agar yahi order detail panel mein khula hai to woh bhi refresh karo
        if (this.selectedOrder?.order_id === event.order_id) {
          this.viewDetail(event.order_id!);
        }

        // 5 seconds baad notification clear karo
        setTimeout(() => {
          this.wsNotification = '';
          this.cdr.detectChanges();
        }, 5000);
      }
    });
  }

  ngOnDestroy(): void {
    this.wsSub?.unsubscribe();
  }

  // Load orders
  loadOrders(): void {
    this.isLoadingList = true;
    this.listError     = '';

    this.orderService.getOrders().subscribe({
      next: (data) => {
        this.orders        = data;
        this.isLoadingList = false;
        this.cdr.detectChanges();   // ← force UI update
      },
      error: () => {
        this.isLoadingList = false;
        this.listError     = 'Failed to load orders.';
        this.cdr.detectChanges();
      }
    });
  }

  // Add item row
  addItem(): void {
    this.formItems = [...this.formItems, { product_id: '', quantity: '' }];
  }

  // Remove item row
  removeItem(index: number): void {
    if (this.formItems.length > 1) {
      this.formItems = this.formItems.filter((_, i) => i !== index);
    }
  }

  // Place Order
  placeOrder(): void {
    if (!this.warehouseId) {
      this.placeError = 'Please enter Warehouse ID.';
      this.cdr.detectChanges();
      return;
    }

    for (const item of this.formItems) {
      if (!item.product_id || !item.quantity) {
        this.placeError = 'Please fill all product fields.';
        this.cdr.detectChanges();
        return;
      }
    }

    this.isPlacing    = true;
    this.placeError   = '';
    this.placeSuccess = '';
    this.cdr.detectChanges();   // ← show "Placing..." immediately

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
        this.placeSuccess = `✅ Order #${order.order_id} placed successfully!`;
        this.showForm     = false;
        this.warehouseId  = '';
        this.priority     = '0';
        this.formItems    = [{ product_id: '', quantity: '' }];
        this.placeError   = '';
        this.cdr.detectChanges();   // ← show success message
        this.loadOrders();
      },
      error: (err) => {
        this.isPlacing  = false;
        this.placeError = err.error?.detail ?? 'Failed to place order.';
        this.cdr.detectChanges();   // ← show error message
      }
    });
  }

  // View order detail
  viewDetail(orderId: number): void {
    this.isLoadingDetail = true;
    this.detailError     = '';
    this.selectedOrder   = null;
    this.reserveMessage  = '';
    this.reserveError    = '';
    this.cancelMessage   = '';
    this.cdr.detectChanges();

    this.orderService.getOrderDetail(orderId).subscribe({
      next: (data) => {
        this.selectedOrder   = data;
        this.isLoadingDetail = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.isLoadingDetail = false;
        this.detailError     = 'Failed to load order detail.';
        this.cdr.detectChanges();
      }
    });
  }

  closeDetail(): void {
    this.selectedOrder = null;
    this.cdr.detectChanges();
  }

  // Reserve Stock
  reserveStock(): void {
    if (!this.selectedOrder) return;

    this.isReserving    = true;
    this.reserveMessage = '';
    this.reserveError   = '';
    this.cdr.detectChanges();

    this.orderService.reserveStock(
      this.selectedOrder.order_id,
      this.selectedOrder.warehouse_id
    ).subscribe({
      next: (res) => {
        this.isReserving    = false;
        this.reserveMessage = res.message ?? '✅ Stock reserved successfully!';
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isReserving  = false;
        this.reserveError = err.error?.detail ?? 'Reservation failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // Reset form fields
  resetForm(): void {
    this.warehouseId  = '';
    this.priority     = '0';
    this.formItems    = [{ product_id: '', quantity: '' }];
    this.placeError   = '';
    this.placeSuccess = '';
    this.cdr.detectChanges();
  }

  // Cancel Order
  cancelOrder(orderId: number): void {
    if (!confirm('Cancel this order?')) return;

    this.isCancelling  = true;
    this.cancelMessage = '';
    this.cdr.detectChanges();

    this.orderService.cancelOrder(orderId).subscribe({
      next: () => {
        this.isCancelling  = false;
        this.cancelMessage = '✅ Order cancelled.';
        this.selectedOrder = null;
        this.cdr.detectChanges();
        this.loadOrders();
      },
      error: (err) => {
        this.isCancelling  = false;
        this.cancelMessage = err.error?.detail ?? 'Cancel failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // PAY NOW
  payNow(result: 'success' | 'failure'): void {
    if (!this.selectedOrder) return;
    this.isPaying   = true;
    this.payMessage = '';
    this.payError   = '';
    this.cdr.detectChanges();

    this.paymentService.simulate(this.selectedOrder.order_id, result).subscribe({
      next: (res) => {
        this.isPaying   = false;
        this.payMessage = res.success
          ? `✅ Payment successful! Order confirmed. TXN: ${res.payment.transaction_reference}`
          : `❌ Payment failed. Order cancelled. Stock released.`;
        this.cdr.detectChanges();
        this.loadOrders();
        if (this.selectedOrder) this.viewDetail(this.selectedOrder.order_id);
      },
      error: (err) => {
        this.isPaying = false;
        this.payError = err.error?.detail ?? 'Payment failed. Try again.';
        this.cdr.detectChanges();
      }
    });
  }

  // Status badge class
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

