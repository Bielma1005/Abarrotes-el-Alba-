import { Routes } from '@angular/router';

import { authGuard, invitadoGuard } from './core/services/auth.guard';

export const routes: Routes = [
  { path: '', redirectTo: 'inicio', pathMatch: 'full' },
  {
    path: 'login',
    title: 'Iniciar sesión | El Alba',
    canActivate: [invitadoGuard],
    loadComponent: () =>
      import('./features/auth/pages/login-page/login-page').then((m) => m.LoginPage),
  },
  {
    path: 'cambiar-contrasena',
    title: 'Cambiar contraseña | El Alba',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/auth/pages/cambiar-contrasena-page/cambiar-contrasena-page').then(
        (m) => m.CambiarContrasenaPage
      ),
  },
  {
    path: 'inicio',
    title: 'Inicio | El Alba',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/inicio/pages/inicio-page/inicio-page').then((m) => m.InicioPage),
  },
  {
    path: 'productos',
    title: 'Productos | El Alba',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/productos/pages/productos-page/productos-page').then(
        (m) => m.ProductosPage
      ),
  },
  {
    path: 'ubicaciones',
    title: 'Ubicaciones | El Alba',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/ubicaciones/pages/ubicaciones-page/ubicaciones-page').then(
        (m) => m.UbicacionesPage
      ),
  },
  {
    path: 'administracion',
    title: 'Personal | El Alba',
    canActivate: [authGuard],
    data: { encargado: true },
    loadComponent: () =>
      import('./features/auth/pages/administracion-page/administracion-page').then(
        (m) => m.AdministracionPage
      ),
  },
  { path: '**', redirectTo: 'inicio' },
];
