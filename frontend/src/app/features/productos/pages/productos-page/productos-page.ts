import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';

import { SearchBox } from '../../../../shared/components/search-box/search-box';
import { normalizar } from '../../../../shared/utils/texto';
import { ProductoForm } from '../../components/producto-form/producto-form';
import { ProductoLista } from '../../components/producto-lista/producto-lista';
import { SeccionGaleria } from '../../components/seccion-galeria/seccion-galeria';
import { SECCIONES, Seccion } from '../../models/producto.model';
import { ProductosService } from '../../services/productos.service';
import { quedanPocas, tieneUbicacion } from '../../utils/producto.utils';

type Filtro = '' | 'sin-ubicacion' | 'pocas';

@Component({
  selector: 'app-productos-page',
  imports: [SearchBox, SeccionGaleria, ProductoLista, ProductoForm],
  templateUrl: './productos-page.html',
  styleUrl: './productos-page.scss',
})
export class ProductosPage implements OnInit {
  servicio = inject(ProductosService);
  private ruta = inject(ActivatedRoute);

  buscar = signal('');
  seccion = signal<Seccion | null>(null);
  categoria = signal('');
  filtro = signal<Filtro>('');
  mostrarFormulario = signal(false);

  /** Cuántos productos tiene cada sección (para las tarjetas). */
  resumenSecciones = computed(() =>
    SECCIONES.map((s) => ({
      ...s,
      total: this.servicio.todos().filter((p) => p.seccion === s.valor).length,
    }))
  );

  /** Categorías de la sección elegida (o de todas). */
  categoriasDisponibles = computed(() => {
    const seccion = this.seccion();
    const productos = this.servicio.todos().filter((p) => !seccion || p.seccion === seccion);
    return [...new Set(productos.map((p) => p.categoria))].sort();
  });

  resultados = computed(() => {
    const texto = normalizar(this.buscar());
    const seccion = this.seccion();
    const categoria = this.categoria();
    const filtro = this.filtro();

    return this.servicio
      .todos()
      .filter((p) => !seccion || p.seccion === seccion)
      .filter((p) => !categoria || p.categoria === categoria)
      .filter((p) => filtro !== 'sin-ubicacion' || !tieneUbicacion(p))
      .filter((p) => filtro !== 'pocas' || p.unidades === 0 || quedanPocas(p))
      .filter(
        (p) =>
          !texto ||
          normalizar(`${p.nombre} ${p.marca} ${p.presentacion} ${p.categoria}`).includes(texto)
      )
      .sort((a, b) => a.nombre.localeCompare(b.nombre, 'es'));
  });

  hayFiltros = computed(
    () => !!(this.buscar() || this.seccion() || this.categoria() || this.filtro())
  );

  ngOnInit() {
    // Permite llegar con filtros desde Inicio: /productos?q=leche o ?filtro=pocas
    const params = this.ruta.snapshot.queryParamMap;
    this.buscar.set(params.get('q') ?? '');
    const filtro = params.get('filtro');
    if (filtro === 'sin-ubicacion' || filtro === 'pocas') this.filtro.set(filtro);
  }

  elegirSeccion(seccion: Seccion | null) {
    this.seccion.set(seccion);
    this.categoria.set('');
  }

  alternarFiltro(filtro: Filtro) {
    this.filtro.set(this.filtro() === filtro ? '' : filtro);
  }

  limpiar() {
    this.buscar.set('');
    this.seccion.set(null);
    this.categoria.set('');
    this.filtro.set('');
  }
}
