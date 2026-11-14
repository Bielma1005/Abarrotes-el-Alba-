import { CanActivateFn, Router } from '@angular/router';
import { inject } from '@angular/core';

import { AuthService } from './auth.service';

export const authGuard: CanActivateFn = async (route, state) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  await auth.inicializar();

  const usuario = auth.usuario();
  if (!usuario) {
    return router.createUrlTree(['/login'], { queryParams: { returnUrl: state.url } });
  }

  if (usuario.debe_cambiar_contrasena && route.routeConfig?.path !== 'cambiar-contrasena') {
    return router.createUrlTree(['/cambiar-contrasena']);
  }

  if (route.data['encargado'] && usuario.rol !== 'encargado') {
    return router.createUrlTree(['/inicio']);
  }

  return true;
};

export const invitadoGuard: CanActivateFn = async () => {
  const auth = inject(AuthService);
  const router = inject(Router);
  await auth.inicializar();

  const usuario = auth.usuario();
  if (!usuario) return true;
  return usuario.debe_cambiar_contrasena
    ? router.createUrlTree(['/cambiar-contrasena'])
    : router.createUrlTree(['/inicio']);
};
