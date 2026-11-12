import { Component, computed, inject, linkedSignal } from '@angular/core';

import { ProductoLista } from '../../../productos/components/producto-lista/producto-lista';
import { ProductoFoto } from '../../../productos/components/producto-foto/producto-foto';
import { SIN_UBICACION } from '../../../productos/models/producto.model';
import { ProductosService } from '../../../productos/services/productos.service';

const distribucionMapa: Record<string, string> = {
  Entrada: 'entrada',
  Mostrador: 'mostrador',
  Abarrotes: 'abarrotes',
  Refrigerador: 'refrigerador',
  Ferretería: 'ferreteria',
  Ropa: 'ropa',
  'Mezcal y típicos': 'mezcal',
  Bodega: 'bodega',
};

@Component({
  selector: 'app-ubicaciones-page',
  imports: [ProductoLista, ProductoFoto],
  templateUrl: './ubicaciones-page.html',
  styleUrl: './ubicaciones-page.scss',
})
export class UbicacionesPage {
  servicio = inject(ProductosService);
  sinUbicacion = SIN_UBICACION;

  /** Cada zona con cuántos productos tiene. */
  zonas = computed(() => {
    const todos = this.servicio.todos();
    const contar = (zona: string) => todos.filter((p) => p.ubicacion.zona === zona).length;

    return [
      ...this.servicio.zonas().map((nombre) => ({ nombre, total: contar(nombre) })),
      { nombre: SIN_UBICACION, total: contar(SIN_UBICACION) },
    ];
  });

  zonasMapa = computed(() =>
    this.zonas().filter((zona) => zona.nombre !== SIN_UBICACION).map((zona) => ({
      ...zona,
      area: distribucionMapa[zona.nombre] ?? 'auto',
      muestras: this.servicio
        .todos()
        .filter((producto) => producto.ubicacion.zona === zona.nombre)
        .slice(0, 2),
    }))
  );

  totalSinUbicacion = computed(
    () => this.zonas().find((zona) => zona.nombre === SIN_UBICACION)?.total ?? 0
  );

  /** Zona abierta: al inicio, la primera que tenga productos. */
  elegida = linkedSignal(
    () => this.zonas().find((z) => z.total > 0 && z.nombre !== SIN_UBICACION)?.nombre ?? SIN_UBICACION
  );

  productosDeZona = computed(() =>
    this.servicio
      .todos()
      .filter((p) => p.ubicacion.zona === this.elegida())
      .sort((a, b) => (a.ubicacion.estante ?? 99) - (b.ubicacion.estante ?? 99) || a.nombre.localeCompare(b.nombre, 'es'))
  );
}
