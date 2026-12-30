
import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

// Check whether user is logged in
export const authGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (authService.isLoggedIn()) {
    return true;
  }

  return router.createUrlTree(['/login']);
};

// Check whether user has the required role
export const roleGuard: CanActivateFn = (route) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (!authService.isLoggedIn()) {
    return router.createUrlTree(['/login']);
  }

  const allowedRoles: string[] = route.data['roles'] || [];
  const userRoles = authService.getUserRoles();

  const hasPermission = allowedRoles.some(
    role => userRoles.includes(role)
  );

  if (hasPermission) {
    return true;
  }

  return router.createUrlTree(['/login']);
};
