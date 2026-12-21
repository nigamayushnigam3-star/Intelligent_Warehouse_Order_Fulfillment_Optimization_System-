// =============================================
// WEBSOCKET SERVICE
// =============================================
// Backend se real-time connection maintain karta hai.
//
// Features:
//   1. Connect to ws://localhost:8000/ws/orders
//   2. Auto reconnect — agar connection toot jaaye
//      to 3 seconds baad automatically reconnect karo
//   3. Messages receive karo aur Observable se share karo
//   4. Ping bhejo — connection alive rakhne ke liye
// =============================================

import { Injectable, OnDestroy } from '@angular/core';
import { Subject, Observable } from 'rxjs';

// WebSocket se aane wala message ka structure
export interface WsOrderEvent {
  type:            string;   // "order_update" / "connected" / "pong"
  order_id?:       number;
  status?:         string;
  previous_status?: string;
  message?:        string;
  clients?:        number;
}

@Injectable({ providedIn: 'root' })
export class WebSocketService implements OnDestroy {

  private ws:          WebSocket | null = null;
  private wsUrl        = 'ws://localhost:8000/ws/orders';
  private reconnectMs  = 3000;   // 3 seconds baad reconnect
  private pingInterval: any;     // ping timer
  private reconnectTimeout: any; // reconnect timer
  private isDestroyed  = false;

  // Subject — har incoming message yahan aayega
  // Components isko subscribe karenge
  private messageSubject = new Subject<WsOrderEvent>();

  // Connection status
  private connectedSubject = new Subject<boolean>();

  constructor() {
    this.connect();
  }

  // -------------------------------------------------
  // CONNECT
  // WebSocket connection banao
  // -------------------------------------------------
  connect(): void {
    if (this.isDestroyed) return;

    try {
      this.ws = new WebSocket(this.wsUrl);

      this.ws.onopen = () => {
        console.log('[WS] Connected to WareFlow');
        this.connectedSubject.next(true);
        this.startPing();
      };

      this.ws.onmessage = (event) => {
        try {
          const data: WsOrderEvent = JSON.parse(event.data);
          this.messageSubject.next(data);
        } catch {
          // Invalid JSON — ignore
        }
      };

      this.ws.onerror = () => {
        console.warn('[WS] Connection error');
        this.connectedSubject.next(false);
      };

      this.ws.onclose = () => {
        console.warn('[WS] Disconnected');
        this.connectedSubject.next(false);
        this.stopPing();

        // Auto reconnect
        if (!this.isDestroyed) {
          this.reconnectTimeout = setTimeout(() => {
            console.log('[WS] Reconnecting...');
            this.connect();
          }, this.reconnectMs);
        }
      };

    } catch (err) {
      console.warn('[WS] Could not create WebSocket:', err);
    }
  }

  // -------------------------------------------------
  // PING — connection alive rakhne ke liye
  // Har 30 seconds pe ping bhejo
  // -------------------------------------------------
  private startPing(): void {
    this.stopPing();
    this.pingInterval = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.ws.send('ping');
      }
    }, 30000);
  }

  private stopPing(): void {
    if (this.pingInterval) {
      clearInterval(this.pingInterval);
      this.pingInterval = null;
    }
  }

  // -------------------------------------------------
  // MESSAGES$ — components yeh subscribe karein
  // Sirf order_update events milenge
  // -------------------------------------------------
  get messages$(): Observable<WsOrderEvent> {
    return this.messageSubject.asObservable();
  }

  // Connection status Observable
  get connected$(): Observable<boolean> {
    return this.connectedSubject.asObservable();
  }

  // Connection status check
  get isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }

  // -------------------------------------------------
  // CLEANUP — service destroy hone pe
  // -------------------------------------------------
  ngOnDestroy(): void {
    this.isDestroyed = true;
    this.stopPing();
    clearTimeout(this.reconnectTimeout);
    this.ws?.close();
  }
}
