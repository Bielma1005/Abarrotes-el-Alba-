import { Component, input, output, signal } from '@angular/core';

import { Seccion } from '../../models/producto.model';

export interface SeccionResumen {
  valor: Seccion;
  nombre: string;
  total: number;
}

/**
 * Tarjetas con foto de cada sección de la tienda.
 * Las fotos van en public/secciones/<seccion>.jpg (ej. public/secciones/ropa.jpg).
 */
@Component({
  selector: 'app-seccion-galeria',
  imports: [],
  templateUrl: './seccion-galeria.html',
  styleUrl: './seccion-galeria.scss',
})
export class SeccionGaleria {
  secciones = input.required<SeccionResumen[]>();
  elegida = input<Seccion | null>(null);

  elegir = output<Seccion | null>();

  /** Secciones cuya foto no existe todavía. */
  sinFoto = signal(new Set<Seccion>());

  alFallarFoto(seccion: Seccion) {
    this.sinFoto.update((s) => new Set(s).add(seccion));
  }

  alTocar(seccion: Seccion) {
    this.elegir.emit(this.elegida() === seccion ? null : seccion);
  }
}
