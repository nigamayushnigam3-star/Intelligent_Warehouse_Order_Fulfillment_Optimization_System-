// =============================================
// AUTH GUARD
// =============================================
// Yeh guard route ko protect karta hai.
// Agar user logged in nahi hai aur kisi
// protected page pe jaane ki koshish kare,
// to use login page pe redirect kar do.
//
// Use kaise hota hai?
//   canActivate: [authGuard]  → route pe lagao
// =============================================

import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const authGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);

  // Agar logged in hai to page khulne do
  if (authService.isLoggedIn()) {
    return true;
  }

  // Nahi to login page pe bhej do
  router.navigate(['/login']);
  return false;
};
