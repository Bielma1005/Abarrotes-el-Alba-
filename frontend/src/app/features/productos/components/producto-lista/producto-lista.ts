import { CurrencyPipe } from '@angular/common';
import { Component, input, output } from '@angular/core';

import { Producto } from '../../models/producto.model';
import { avisoExistencias, tieneUbicacion, textoUbicacion } from '../../utils/producto.utils';
import { ProductoFoto } from '../producto-foto/producto-foto';

@Component({
  selector: 'app-producto-lista',
  imports: [CurrencyPipe, ProductoFoto],
  templateUrl: './producto-lista.html',
  styleUrl: './producto-lista.scss',
})
export class ProductoLista {
  productos = input.required<Producto[]>();
  mostrarUbicacion = input(true);
  textoVacio = input('No hay productos para mostrar.');

  seleccionar = output<Producto>();

  protected tieneUbicacion = tieneUbicacion;
  protected textoUbicacion = textoUbicacion;
  protected avisoExistencias = avisoExistencias;
}
