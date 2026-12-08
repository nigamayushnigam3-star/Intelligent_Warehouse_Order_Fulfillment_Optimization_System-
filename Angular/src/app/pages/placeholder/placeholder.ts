// =============================================
// PLACEHOLDER COMPONENT
// =============================================
// Yeh ek simple "Coming Soon" page hai.
// Jab tak kisi page ka actual component nahi
// banta, yeh dikhega — aur login pe redirect
// nahi hoga.
// =============================================

import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-placeholder',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="placeholder-page">
      <div class="placeholder-card">
        <span class="placeholder-icon">🚧</span>
        <h2>{{ pageName }}</h2>
        <p>This page is under construction and will be available soon.</p>
      </div>
    </div>
  `,
  styles: [`
    .placeholder-page {
      display: flex;
      align-items: center;
      justify-content: center;
      height: 60vh;
    }
    .placeholder-card {
      background: white;
      border-radius: 12px;
      padding: 48px 40px;
      text-align: center;
      box-shadow: 0 1px 6px rgba(0,0,0,0.08);
      max-width: 400px;
    }
    .placeholder-icon {
      font-size: 48px;
    }
    h2 {
      font-size: 22px;
      color: #2d3748;
      margin: 16px 0 8px;
    }
    p {
      color: #718096;
      font-size: 14px;
      line-height: 1.6;
    }
  `]
})
export class PlaceholderComponent implements OnInit {
  pageName = 'Coming Soon';

  constructor(private route: ActivatedRoute) {}

  ngOnInit(): void {
    // URL se page ka naam nikaalo
    // e.g. /dashboard/warehouses → "Warehouses"
    const path = this.route.snapshot.url[0]?.path ?? '';
    this.pageName = path.charAt(0).toUpperCase() + path.slice(1);
  }
}
