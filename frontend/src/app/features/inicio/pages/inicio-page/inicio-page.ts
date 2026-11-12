import { Component, computed, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { ProductoLista } from '../../../productos/components/producto-lista/producto-lista';
import { ProductosService } from '../../../productos/services/productos.service';
import { SearchBox } from '../../../../shared/components/search-box/search-box';

@Component({
  selector: 'app-inicio-page',
  imports: [RouterLink, SearchBox, ProductoLista],
  templateUrl: './inicio-page.html',
  styleUrl: './inicio-page.scss',
})
export class InicioPage {
  servicio = inject(ProductosService);
  private router = inject(Router);

  texto = signal('');

  /** Los 5 productos que se movieron más recientemente. */
  recientes = computed(() =>
    this.servicio
      .todos()
      .filter((p) => p.ubicacion_actualizada)
      .sort((a, b) => b.ubicacion_actualizada!.localeCompare(a.ubicacion_actualizada!))
      .slice(0, 5)
  );

  irABuscar(texto: string) {
    this.router.navigate(['/productos'], { queryParams: texto ? { q: texto } : {} });
  }
}
