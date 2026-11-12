import { HttpClient } from '@angular/common/http';
import { computed, inject, Injectable, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

import { environment } from '../../../../environments/environment';
import { Producto, ProductoNuevo, Ubicacion } from '../models/producto.model';

@Injectable({
  providedIn: 'root',
})
export class ProductosService {
  private http = inject(HttpClient);
  private apiUrl = `${environment.apiUrl}/productos`;

  /** Todos los productos. Las páginas filtran sobre esta lista. */
  todos = signal<Producto[]>([]);
  zonas = signal<string[]>([]);
  cargando = signal(false);
  error = signal<string | null>(null);

  /** Producto abierto en la ventana de detalle (null = cerrada). */
  seleccionado = signal<Producto | null>(null);

  categorias = computed(() => [...new Set(this.todos().map((p) => p.categoria))].sort());

  cargar() {
    this.cargando.set(true);
    this.error.set(null);

    this.http.get<Producto[]>(`${this.apiUrl}/`).subscribe({
      next: (respuesta) => {
        this.todos.set(respuesta);
        this.cargando.set(false);
      },
      error: () => {
        this.error.set('No se pudo conectar con el servidor. Revisa que el backend esté encendido.');
        this.cargando.set(false);
      },
    });
  }

  cargarZonas() {
    this.http.get<string[]>(`${this.apiUrl}/zonas`).subscribe({
      next: (respuesta) => this.zonas.set(respuesta),
    });
  }

  abrir(producto: Producto) {
    this.seleccionado.set(producto);
  }

  cerrar() {
    this.seleccionado.set(null);
  }

  moverProducto(id: number, ubicacion: Ubicacion): Observable<Producto> {
    return this.http.put<Producto>(`${this.apiUrl}/${id}/ubicacion`, ubicacion).pipe(
      tap((actualizado) => {
        this.reemplazar(actualizado);
        if (!this.zonas().includes(actualizado.ubicacion.zona)) this.cargarZonas();
      })
    );
  }

  subirImagen(id: number, archivo: File): Observable<Producto> {
    const datos = new FormData();
    datos.append('archivo', archivo);

    return this.http
      .post<Producto>(`${this.apiUrl}/${id}/imagen`, datos)
      .pipe(tap((actualizado) => this.reemplazar(actualizado)));
  }

  registrarProducto(datos: ProductoNuevo): Observable<Producto> {
    return this.http
      .post<Producto>(`${this.apiUrl}/`, datos)
      .pipe(tap((nuevo) => this.todos.update((lista) => [...lista, nuevo])));
  }

  /** Cambia un producto en la lista (y en la ventana, si está abierto). */
  private reemplazar(actualizado: Producto) {
    this.todos.update((lista) => lista.map((p) => (p.id === actualizado.id ? actualizado : p)));
    if (this.seleccionado()?.id === actualizado.id) this.seleccionado.set(actualizado);
  }
}
