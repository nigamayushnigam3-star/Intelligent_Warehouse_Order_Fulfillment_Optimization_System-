// =============================================
// AUTH INTERCEPTOR
// =============================================
// Yeh interceptor automatically har HTTP request
// ke saath Authorization header attach karta hai.
//
// Matlab aapko har service mein manually
// token add nahi karna padega — yeh apne aap
// har request pe laga deta hai.
//
// Example:
//   Request:  GET /auth/me
//   Header:   Authorization: Bearer eyJhbGc...
// =============================================

import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from '../services/auth.service';

export const authInterceptor: HttpInterceptorFn = (request, next) => {
  const authService = inject(AuthService);
  const token = authService.getToken();

  // Agar token hai to request mein header add karo
  if (token) {
    const requestWithToken = request.clone({
      setHeaders: {
        Authorization: `Bearer ${token}`
      }
    });
    return next(requestWithToken);
  }

  // Token nahi hai to request as-is bhej do (login request ke liye)
  return next(request);
};
