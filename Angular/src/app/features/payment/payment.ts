// =============================================
// PAYMENT COMPONENT
// =============================================
// 3 sections:
//   1. Simulate Payment — success/failure
//   2. Recovery Feedback — payment result UI
//   3. Expiry Management — check + set expiry
// =============================================

import { Component, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { PaymentService, PaymentResult } from '../../core/services/payment.service';

@Component({
  selector: 'app-payment',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './payment.html',
  styleUrl: './payment.scss'
})
export class PaymentComponent {

  // --- Payment Simulation ---
  orderId       = '';
  paymentResult = '';    // 'success' or 'failure'
  isSimulating  = false;
  simResult:    PaymentResult | null = null;
  simError      = '';

  // --- Expiry Management ---
  expiryOrderId  = '';
  expiryMinutes  = '15';
  isSettingExpiry = false;
  expirySetMsg    = '';
  expirySetError  = '';

  isCheckingExpiry = false;
  expiryCheckResult: any = null;

  constructor(
    private paymentService: PaymentService,
    private cdr: ChangeDetectorRef
  ) {}

  // -------------------------------------------------
  // SIMULATE PAYMENT
  // -------------------------------------------------
  onSimulate(): void {
    if (!this.orderId || !this.paymentResult) {
      this.simError = 'Please enter Order ID and select payment result.';
      this.cdr.detectChanges();
      return;
    }

    this.isSimulating = true;
    this.simResult    = null;
    this.simError     = '';
    this.cdr.detectChanges();

    this.paymentService.simulate(
      parseInt(this.orderId),
      this.paymentResult as 'success' | 'failure'
    ).subscribe({
      next: (result) => {
        this.isSimulating = false;
        this.simResult    = result;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isSimulating = false;
        this.simError     = err.error?.detail ?? 'Payment simulation failed.';
        this.cdr.detectChanges();
      }
    });
  }

  resetSimulation(): void {
    this.simResult    = null;
    this.orderId      = '';
    this.paymentResult = '';
    this.simError     = '';
    this.cdr.detectChanges();
  }

  // -------------------------------------------------
  // SET EXPIRY
  // -------------------------------------------------
  onSetExpiry(): void {
    if (!this.expiryOrderId) {
      this.expirySetError = 'Please enter Order ID.';
      this.cdr.detectChanges();
      return;
    }

    this.isSettingExpiry = true;
    this.expirySetMsg    = '';
    this.expirySetError  = '';
    this.cdr.detectChanges();

    this.paymentService.setExpiry(
      parseInt(this.expiryOrderId),
      parseInt(this.expiryMinutes) || 15
    ).subscribe({
      next: (res) => {
        this.isSettingExpiry = false;
        this.expirySetMsg    = `✅ Expiry set! Reservation expires at: ${res.expires_at}`;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isSettingExpiry = false;
        this.expirySetError  = err.error?.detail ?? 'Failed to set expiry.';
        this.cdr.detectChanges();
      }
    });
  }

  // -------------------------------------------------
  // CHECK EXPIRY (release expired reservations)
  // -------------------------------------------------
  onCheckExpiry(): void {
    this.isCheckingExpiry = true;
    this.expiryCheckResult = null;
    this.cdr.detectChanges();

    this.paymentService.checkExpiry().subscribe({
      next: (res) => {
        this.isCheckingExpiry  = false;
        this.expiryCheckResult = res;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.isCheckingExpiry = false;
        this.expirySetError   = err.error?.detail ?? 'Expiry check failed.';
        this.cdr.detectChanges();
      }
    });
  }
}
