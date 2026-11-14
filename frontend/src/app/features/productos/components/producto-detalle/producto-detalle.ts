import { CurrencyPipe, DatePipe } from '@angular/common';
import { Component, computed, effect, inject, linkedSignal, signal } from '@angular/core';

import { AvisosService } from '../../../../core/services/avisos.service';
import { AuthService, CambioUbicacionHistorial } from '../../../../core/services/auth.service';
import { haceCuanto } from '../../../../shared/utils/fechas';
import { SIN_UBICACION } from '../../models/producto.model';
import { ProductosService } from '../../services/productos.service';
import { avisoExistencias, tieneUbicacion, textoUbicacion } from '../../utils/producto.utils';
import { ProductoFoto } from '../producto-foto/producto-foto';

/**
 * Ventana con la información de un producto.
 * Desde aquí se cambia su ubicación y su foto.
 */
@Component({
  selector: 'app-producto-detalle',
  imports: [CurrencyPipe, DatePipe, ProductoFoto],
  templateUrl: './producto-detalle.html',
  styleUrl: './producto-detalle.scss',
  host: { '(document:keydown.escape)': 'cerrar()' },
})
export class ProductoDetalle {
  servicio = inject(ProductosService);
  private auth = inject(AuthService);
  private avisos = inject(AvisosService);

  producto = this.servicio.seleccionado;
  historial = signal<CambioUbicacionHistorial[]>([]);
  historialCargando = signal(false);
  historialError = signal('');

  // Lo que se va eligiendo en el formulario (se reinicia al abrir otro producto)
  zona = linkedSignal(() => {
    const p = this.producto();
    return p && tieneUbicacion(p) ? p.ubicacion.zona : '';
  });
  estante = linkedSignal(() => this.producto()?.ubicacion.estante ?? null);
  escribiendoOtra = linkedSignal(() => {
    const p = this.producto();
    return !!p && tieneUbicacion(p) && !this.servicio.zonas().includes(p.ubicacion.zona);
  });

  guardando = signal(false);
  subiendoFoto = signal(false);

  constructor() {
    effect((onCleanup) => {
      const producto = this.producto();
      this.historial.set([]);
      this.historialError.set('');
      if (!producto) return;

      this.historialCargando.set(true);
      const solicitud = this.auth.historialProducto(producto.id).subscribe({
        next: (cambios) => {
          this.historial.set(cambios);
          this.historialCargando.set(false);
        },
        error: () => {
          this.historialError.set('No se pudo cargar el historial de cambios.');
          this.historialCargando.set(false);
        },
      });
      onCleanup(() => solicitud.unsubscribe());
    });
  }

  hayCambios = computed(() => {
    const p = this.producto();
    if (!p || !this.zona().trim()) return false;
    return this.zona().trim() !== p.ubicacion.zona || this.estante() !== p.ubicacion.estante;
  });

  protected tieneUbicacion = tieneUbicacion;
  protected textoUbicacion = textoUbicacion;
  protected avisoExistencias = avisoExistencias;
  protected haceCuanto = haceCuanto;

  elegirZona(zona: string) {
    this.escribiendoOtra.set(false);
    this.zona.set(zona);
  }

  elegirOtra() {
    this.escribiendoOtra.set(true);
    this.zona.set('');
  }

  cambiarEstante(valor: string) {
    const numero = Number(valor);
    this.estante.set(valor && numero >= 1 ? Math.floor(numero) : null);
  }

  guardar() {
    const p = this.producto();
    if (!p || !this.hayCambios()) return;

    const zona = this.zona().trim();
    this.guardando.set(true);

    this.servicio.moverProducto(p.id, { zona, estante: this.estante() }).subscribe({
      next: () => {
        this.guardando.set(false);
        this.servicio.cerrar();
        this.avisos.exito(`${p.nombre} ahora está en ${zona}.`);
      },
      error: () => {
        this.guardando.set(false);
        this.avisos.error('No se pudo guardar. Revisa que el servidor esté encendido.');
      },
    });
  }

  subirFoto(evento: Event) {
    const input = evento.target as HTMLInputElement;
    const archivo = input.files?.[0];
    const p = this.producto();
    input.value = '';
    if (!archivo || !p) return;

    this.subiendoFoto.set(true);
    this.servicio.subirImagen(p.id, archivo).subscribe({
      next: () => {
        this.subiendoFoto.set(false);
        this.avisos.exito('Foto guardada.');
      },
      error: (err) => {
        this.subiendoFoto.set(false);
        this.avisos.error(err?.error?.detail ?? 'No se pudo subir la foto.');
      },
    });
  }

  cerrar() {
    if (this.producto() && !this.guardando()) this.servicio.cerrar();
  }

  protected readonly SIN_UBICACION = SIN_UBICACION;
}
