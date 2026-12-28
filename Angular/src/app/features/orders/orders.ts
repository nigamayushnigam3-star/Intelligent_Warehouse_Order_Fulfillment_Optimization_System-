// =============================================
// ORDERS COMPONENT
// =============================================

import { Component, OnInit, OnDestroy, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Subscription } from 'rxjs';
import { OrderService, Order, OrderDetail } from '../../core/services/order.service';
import { WebSocketService, WsOrderEvent } from '../../core/services/websocket.service';
import { PaymentService } from '../../core/services/payment.service';
import { InventoryService, InventoryItem } from '../../core/services/inventory';
import { WarehouseService, Warehouse } from '../../core/services/warehouse.service';
import { AuthService } from '../../services/auth.service';
import { RouteService } from '../../core/services/route.service';

// Customer ke liye product display structure
interface ProductOption {
  inventory_id:       number;
  warehouse_id:       number;
  warehouse_name:     string;
  product_id:         number;
  product_name:       string;
  sku:                string;
  available_quantity: number;
}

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

  // Available products + warehouses (fetched from inventory)
  availableProducts: ProductOption[] = [];
  warehouses:        Warehouse[]     = [];
  customerLocations: any[]           = [];   // existing customer locations
  cities:            { city: string; latitude: number; longitude: number }[] = [];  // offline geocoding cities
  isLoadingProducts  = false;

  // Place order form
  showForm              = false;
  selectedWarehouseId   = '';
  selectedLocationId    = '';   // existing delivery location
  customerAddress       = '';   // new delivery address (auto-creates location)
  priority              = '0';
  formItems: { product_id: string; quantity: number; product_name: string; available: number }[] = [];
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

  // Status update
  isUpdatingStatus = false;
  statusMessage    = '';
  statusError      = '';

  // Current user roles
  userRoles: string[] = [];

  // WebSocket
  wsConnected    = false;
  wsNotification = '';
  private wsSub: Subscription | null = null;

  constructor(
    private orderService:    OrderService,
    private wsService:       WebSocketService,
    private paymentService:  PaymentService,
    private inventoryService: InventoryService,
    private warehouseService: WarehouseService,
    private authService:     AuthService,
    private routeService:    RouteService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.userRoles = this.authService.getUserRoles();
    this.loadOrders();
    this.connectWebSocket();
  }

  // Role helpers
  isAdmin():       boolean { return this.userRoles.includes('Admin'); }
  isWM():          boolean { return this.userRoles.includes('Warehouse Manager'); }
  isFulfillment(): boolean { return this.userRoles.includes('Order Fulfillment Staff'); }
  isCustomer():    boolean { return this.userRoles.includes('Customer'); }
  canReserve():    boolean { return this.isAdmin() || this.isWM(); }
  canUpdateStatus(): boolean { return this.isAdmin() || this.isWM() || this.isFulfillment(); }

  ngOnDestroy(): void {
    this.wsSub?.unsubscribe();
  }

  // -------------------------------------------------
  // WebSocket
  // -------------------------------------------------
  connectWebSocket(): void {
    this.wsService.connected$.subscribe(status => {
      this.wsConnected = status;
      this.cdr.detectChanges();
    });

    this.wsSub = this.wsService.messages$.subscribe((event: WsOrderEvent) => {
      if (event.type === 'order_update') {
        this.wsNotification = `🔔 Order #${event.order_id} → ${event.status}`;
        this.cdr.detectChanges();
        this.loadOrders();
        if (this.selectedOrder?.order_id === event.order_id) {
          this.viewDetail(event.order_id!);
        }
        setTimeout(() => { this.wsNotification = ''; this.cdr.detectChanges(); }, 5000);
      }
    });
  }

  // -------------------------------------------------
  // Load orders list
  // -------------------------------------------------
  loadOrders(): void {
    this.isLoadingList = true;
    this.orderService.getOrders().subscribe({
      next: (data) => { this.orders = data; this.isLoadingList = false; this.cdr.detectChanges(); },
      error: ()     => { this.isLoadingList = false; this.listError = 'Failed to load orders.'; this.cdr.detectChanges(); }
    });
  }

  // -------------------------------------------------
  // Open form — load inventory products
  // -------------------------------------------------
  openOrderForm(): void {
    this.showForm          = true;
    this.placeError        = '';
    this.placeSuccess      = '';
    this.selectedWarehouseId = '';
    this.selectedLocationId  = '';
    this.customerAddress     = '';
    this.formItems         = [];
    this.isLoadingProducts = true;
    this.cdr.detectChanges();

    // Fetch inventory products
    this.inventoryService.getAll().subscribe({
      next: (items: InventoryItem[]) => {
        const productMap = new Map<number, ProductOption>();
        items.filter(i => i.available_quantity > 0).forEach(i => {
          if (productMap.has(i.product_id)) {
            productMap.get(i.product_id)!.available_quantity += i.available_quantity;
          } else {
            productMap.set(i.product_id, {
              inventory_id: i.inventory_id, warehouse_id: i.warehouse_id,
              warehouse_name: i.warehouse_name, product_id: i.product_id,
              product_name: i.product_name, sku: i.sku,
              available_quantity: i.available_quantity
            });
          }
        });
        this.availableProducts = Array.from(productMap.values());
        this.formItems = [{ product_id: '', quantity: 1, product_name: '', available: 0 }];
        this.isLoadingProducts = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.isLoadingProducts = false;
        this.placeError = 'Failed to load products.';
        this.cdr.detectChanges();
      }
    });

    // Fetch offline city list for delivery address dropdown
    this.routeService.getCities().subscribe({
      next: (c) => {
        this.cities = c;
        this.cdr.detectChanges();
      },
      error: () => {
        this.cities = [];
        this.cdr.detectChanges();
      }
    });

    // Also fetch existing customer locations (previously placed orders)
    this.routeService.getLocations().subscribe({
      next: (locs) => {
        this.customerLocations = locs.filter(l => l.location_type === 'customer');
        this.cdr.detectChanges();
      },
      error: () => { this.customerLocations = []; }
    });
  }

  // -------------------------------------------------
  // When warehouse changes — filter products for that warehouse
  // -------------------------------------------------
  get filteredProducts(): ProductOption[] {
    if (!this.selectedWarehouseId) return this.availableProducts;
    return this.availableProducts.filter(
      p => p.warehouse_id === parseInt(this.selectedWarehouseId)
    );
  }

  // When product is selected in a row — set product name + available
  onProductSelect(index: number): void {
    const pid = parseInt(this.formItems[index].product_id);
    const prod = this.availableProducts.find(p => p.product_id === pid);
    if (prod) {
      this.formItems[index].product_name = prod.product_name;
      this.formItems[index].available    = prod.available_quantity;
    }
    this.cdr.detectChanges();
  }

  // Add another product row
  addItem(): void {
    this.formItems = [...this.formItems, { product_id: '', quantity: 1, product_name: '', available: 0 }];
    this.cdr.detectChanges();
  }

  // Remove product row
  removeItem(index: number): void {
    if (this.formItems.length > 1) {
      this.formItems = this.formItems.filter((_, i) => i !== index);
      this.cdr.detectChanges();
    }
  }

  // -------------------------------------------------
  // Place Order
  // -------------------------------------------------
  placeOrder(): void {
    // Customer ke liye delivery address mandatory hai
    if (this.isCustomer()) {
      const hasAddress = this.customerAddress.trim() || this.selectedLocationId;
      if (!hasAddress) {
        this.placeError = 'Delivery address is required. Please enter your delivery address.';
        this.cdr.detectChanges();
        return;
      }
    }

    for (const item of this.formItems) {
      if (!item.product_id) {
        this.placeError = 'Please select a product for each row.';
        this.cdr.detectChanges();
        return;
      }
      if (item.quantity < 1) {
        this.placeError = 'Quantity must be at least 1.';
        this.cdr.detectChanges();
        return;
      }
      if (item.quantity > item.available) {
        this.placeError = `Only ${item.available} units available for "${item.product_name}".`;
        this.cdr.detectChanges();
        return;
      }
    }

    this.isPlacing    = true;
    this.placeError   = '';
    this.placeSuccess = '';
    this.cdr.detectChanges();

    this.orderService.createOrder({
      idempotency_key:      `order_${Date.now()}`,
      warehouse_id:         undefined,
      delivery_location_id: this.selectedLocationId ? parseInt(this.selectedLocationId) : undefined,
      customer_address:     this.customerAddress.trim() || undefined,
      priority:             parseInt(this.priority) || 0,
      items: this.formItems.map(i => ({
        product_id: parseInt(i.product_id),
        quantity:   i.quantity
      }))
    }).subscribe({
      next: (order) => {
        this.isPlacing    = false;
        this.placeSuccess = `✅ Order #${order.order_id} placed! Proceed to payment.`;
        this.showForm     = false;
        this.cdr.detectChanges();
        this.loadOrders();
      },
      error: (err) => {
        this.isPlacing  = false;
        this.placeError = err.error?.detail ?? 'Failed to place order.';
        this.cdr.detectChanges();
      }
    });
  }

  resetForm(): void {
    this.showForm            = false;
    this.selectedWarehouseId = '';
    this.selectedLocationId  = '';
    this.customerAddress     = '';
    this.priority            = '0';
    this.formItems           = [];
    this.placeError          = '';
    this.cities              = [];
    this.cdr.detectChanges();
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
    this.payMessage      = '';
    this.payError        = '';
    this.cdr.detectChanges();

    this.orderService.getOrderDetail(orderId).subscribe({
      next: (data) => { this.selectedOrder = data; this.isLoadingDetail = false; this.cdr.detectChanges(); },
      error: ()     => { this.isLoadingDetail = false; this.detailError = 'Failed to load detail.'; this.cdr.detectChanges(); }
    });
  }

  closeDetail(): void { this.selectedOrder = null; this.cdr.detectChanges(); }

  // -------------------------------------------------
  // Reserve Stock
  // -------------------------------------------------
  reserveStock(): void {
    if (!this.selectedOrder) return;
    this.isReserving = true; this.reserveMessage = ''; this.reserveError = '';
    this.cdr.detectChanges();

    this.orderService.reserveStock(this.selectedOrder.order_id, this.selectedOrder.warehouse_id).subscribe({
      next: (res) => { this.isReserving = false; this.reserveMessage = res.message ?? '✅ Stock reserved!'; this.cdr.detectChanges(); },
      error: (err) => { this.isReserving = false; this.reserveError = err.error?.detail ?? 'Reservation failed.'; this.cdr.detectChanges(); }
    });
  }

  // -------------------------------------------------
  // Cancel Order
  // -------------------------------------------------
  cancelOrder(orderId: number): void {
    if (!confirm('Cancel this order?')) return;
    this.isCancelling = true; this.cancelMessage = '';
    this.cdr.detectChanges();

    this.orderService.cancelOrder(orderId).subscribe({
      next: ()    => { this.isCancelling = false; this.cancelMessage = '✅ Order cancelled.'; this.selectedOrder = null; this.cdr.detectChanges(); this.loadOrders(); },
      error: (err) => { this.isCancelling = false; this.cancelMessage = err.error?.detail ?? 'Cancel failed.'; this.cdr.detectChanges(); }
    });
  }

  // -------------------------------------------------
  // Pay Now
  // -------------------------------------------------
  payNow(result: 'success' | 'failure'): void {
    if (!this.selectedOrder) return;
    this.isPaying = true; this.payMessage = ''; this.payError = '';
    this.cdr.detectChanges();

    this.paymentService.simulate(this.selectedOrder.order_id, result).subscribe({
      next: (res) => {
        this.isPaying   = false;
        this.payMessage = res.success
          ? `✅ Payment successful! TXN: ${res.payment.transaction_reference}`
          : `❌ Payment failed. Order cancelled.`;
        this.cdr.detectChanges();
        this.loadOrders();
        if (this.selectedOrder) this.viewDetail(this.selectedOrder.order_id);
      },
      error: (err) => { this.isPaying = false; this.payError = err.error?.detail ?? 'Payment failed.'; this.cdr.detectChanges(); }
    });
  }

  // UPDATE STATUS
  updateStatus(newStatus: string): void {
    if (!this.selectedOrder) return;
    this.isUpdatingStatus = true;
    this.statusMessage    = '';
    this.statusError      = '';
    this.cdr.detectChanges();

    this.orderService.updateStatus(this.selectedOrder.order_id, newStatus).subscribe({
      next: () => {
        this.isUpdatingStatus = false;
        this.statusMessage    = `✅ Status updated to "${newStatus}"`;
        this.cdr.detectChanges();
        this.loadOrders();
        if (this.selectedOrder) this.viewDetail(this.selectedOrder.order_id);
      },
      error: (err) => {
        this.isUpdatingStatus = false;
        this.statusError      = err.error?.detail ?? 'Status update failed.';
        this.cdr.detectChanges();
      }
    });
  }

  // Status badge class
  getStatusClass(status: string): string {
    const map: Record<string, string> = {
      pending: 'status-pending', confirmed: 'status-confirmed',
      processing: 'status-processing', shipped: 'status-shipped',
      delivered: 'status-delivered', cancelled: 'status-cancelled'
    };
    return map[status] ?? 'status-pending';
  }
}
