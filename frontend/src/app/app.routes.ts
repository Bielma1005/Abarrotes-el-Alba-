import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: 'inicio', pathMatch: 'full' },
  {
    path: 'inicio',
    title: 'Inicio | El Alba',
    loadComponent: () =>
      import('./features/inicio/pages/inicio-page/inicio-page').then((m) => m.InicioPage),
  },
  {
    path: 'productos',
    title: 'Productos | El Alba',
    loadComponent: () =>
      import('./features/productos/pages/productos-page/productos-page').then(
        (m) => m.ProductosPage
      ),
  },
  {
    path: 'ubicaciones',
    title: 'Ubicaciones | El Alba',
    loadComponent: () =>
      import('./features/ubicaciones/pages/ubicaciones-page/ubicaciones-page').then(
        (m) => m.UbicacionesPage
      ),
  },
  { path: '**', redirectTo: 'inicio' },
];
