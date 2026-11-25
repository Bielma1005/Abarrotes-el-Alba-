import { Component, effect, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';

import { AuthService } from './core/services/auth.service';
import { ProductoDetalle } from './features/productos/components/producto-detalle/producto-detalle';
import { ProductosService } from './features/productos/services/productos.service';
import { Sidebar } from './layout/sidebar/sidebar';
import { Toast } from './shared/components/toast/toast';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, Sidebar, ProductoDetalle, Toast],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {
  auth = inject(AuthService);
  private productos = inject(ProductosService);

  constructor() {
    let usuarioCargado: number | null = null;
    effect(() => {
      const usuario = this.auth.usuario();
      if (!usuario) {
        usuarioCargado = null;
      } else if (usuario.id !== usuarioCargado) {
        usuarioCargado = usuario.id;
        this.productos.cargar();
        this.productos.cargarZonas();
      }
    });
  }
}
