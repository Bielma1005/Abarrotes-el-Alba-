import { Component, inject } from '@angular/core';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';

import { AuthService } from '../../core/services/auth.service';

@Component({
  selector: 'app-sidebar',
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss',
})
export class Sidebar {
  auth = inject(AuthService);
  private router = inject(Router);

  enlaces = [
    { ruta: '/inicio', texto: 'Inicio' },
    { ruta: '/productos', texto: 'Productos' },
    { ruta: '/ubicaciones', texto: 'Ubicaciones' },
  ];

  cerrarSesion() {
    this.auth.cerrarSesion();
    void this.router.navigateByUrl('/login');
  }
}
