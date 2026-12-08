// =============================================
// APP CONFIG
// =============================================
// Poori Angular app ke liye global providers
// yahan configure hote hain.
//
// provideHttpClient  → HTTP calls enable karta hai
// withInterceptors   → auth interceptor attach karta hai
// provideRouter      → routing enable karta hai
// =============================================

import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideHttpClient, withInterceptors } from '@angular/common/http';

import { routes } from './app.routes';
import { authInterceptor } from './interceptors/auth.interceptor';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),

    // Routing setup
    provideRouter(routes),

    // HTTP client + auto-attach JWT token on every request
    provideHttpClient(
      withInterceptors([authInterceptor])
    )
  ]
};
