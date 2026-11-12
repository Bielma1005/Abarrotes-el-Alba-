import { Component, computed, input } from '@angular/core';

import { environment } from '../../../../../environments/environment';
import { aSlug } from '../../../../shared/utils/texto';
import { Producto } from '../../models/producto.model';

/** Muestra la foto del producto, o el dibujo de su categoría si no tiene. */
@Component({
  selector: 'app-producto-foto',
  imports: [],
  templateUrl: './producto-foto.html',
  styleUrl: './producto-foto.scss',
  host: { '[style.--tam]': 'tamano() + "px"' },
})
export class ProductoFoto {
  producto = input.required<Producto>();
  tamano = input(56);

  esFoto = computed(() => !!this.producto().imagen);

  url = computed(() => {
    const p = this.producto();
    return p.imagen
      ? `${environment.apiUrl}${p.imagen}`
      : `categorias/${aSlug(p.categoria)}.svg`;
  });

  alFallar(evento: Event) {
    const img = evento.target as HTMLImageElement;
    if (!img.src.endsWith('categorias/otros.svg')) img.src = 'categorias/otros.svg';
  }
}
