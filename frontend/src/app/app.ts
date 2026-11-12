import { Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';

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
  private productos = inject(ProductosService);

  constructor() {
    // Los productos se cargan una sola vez y todas las páginas los comparten.
    this.productos.cargar();
    this.productos.cargarZonas();
  }
}
