// =============================================
// HOME PAGE (dashboard ke andar)
// =============================================
// Yeh sirf ek welcome page hai jo dashboard
// ke main content area mein dikhega.
// Future mein yahan stats cards aayenge.
// =============================================

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './home.html',
  styleUrl: './home.css'
})
export class HomeComponent implements OnInit {
  userName = '';
  userRoles: string[] = [];

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.userName = this.authService.getUserName();
    this.userRoles = this.authService.getUserRoles();
  }
}
