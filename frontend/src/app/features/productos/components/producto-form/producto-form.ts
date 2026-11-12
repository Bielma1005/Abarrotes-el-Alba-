import { Component, computed, inject, output, signal } from '@angular/core';

import { AvisosService } from '../../../../core/services/avisos.service';
import { SECCIONES, Seccion, SIN_UBICACION } from '../../models/producto.model';
import { ProductosService } from '../../services/productos.service';

/** Ventana para registrar un producto nuevo. */
@Component({
  selector: 'app-producto-form',
  imports: [],
  templateUrl: './producto-form.html',
  styleUrl: './producto-form.scss',
  host: { '(document:keydown.escape)': 'cerrar.emit()' },
})
export class ProductoForm {
  servicio = inject(ProductosService);
  private avisos = inject(AvisosService);

  cerrar = output<void>();

  secciones = SECCIONES;
  sinUbicacion = SIN_UBICACION;

  nombre = signal('');
  marca = signal('');
  presentacion = signal('');
  seccion = signal<Seccion>('abarrotes');
  categoria = signal('');
  precio = signal('');
  unidades = signal('0');
  zona = signal(SIN_UBICACION);

  intentoGuardar = signal(false);
  guardando = signal(false);

  errores = computed(() => ({
    nombre: !this.nombre().trim() ? 'Escribe el nombre del producto.' : '',
    categoria: !this.categoria().trim() ? 'Escribe o elige una categoría.' : '',
    precio:
      this.precio() === '' || Number(this.precio()) < 0 ? 'Escribe un precio válido.' : '',
    unidades: Number(this.unidades()) < 0 ? 'No puede ser negativo.' : '',
  }));

  valido = computed(() => Object.values(this.errores()).every((e) => !e));

  valor(evento: Event): string {
    return (evento.target as HTMLInputElement).value;
  }

  guardar(evento: Event) {
    evento.preventDefault();
    this.intentoGuardar.set(true);
    if (!this.valido()) return;

    this.guardando.set(true);
    this.servicio
      .registrarProducto({
        nombre: this.nombre().trim(),
        marca: this.marca().trim(),
        presentacion: this.presentacion().trim(),
        seccion: this.seccion(),
        categoria: this.categoria().trim(),
        precio_venta: Number(this.precio()),
        unidades: Math.floor(Number(this.unidades()) || 0),
        ubicacion: { zona: this.zona(), estante: null },
      })
      .subscribe({
        next: (nuevo) => {
          this.guardando.set(false);
          this.avisos.exito(`${nuevo.nombre} se registró.`);
          this.cerrar.emit();
        },
        error: () => {
          this.guardando.set(false);
          this.avisos.error('No se pudo registrar. Revisa que el servidor esté encendido.');
        },
      });
  }
}
