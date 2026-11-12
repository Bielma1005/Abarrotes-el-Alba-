import { Producto, SIN_UBICACION } from '../models/producto.model';

/** Con cuántas piezas o menos se avisa que se está acabando. */
export const POCAS_PIEZAS = 1;

export function tieneUbicacion(p: Producto): boolean {
  return p.ubicacion.zona !== SIN_UBICACION;
}

/** 'Abarrotes · Estante 2', o 'Sin ubicación'. */
export function textoUbicacion(p: Producto): string {
  if (!tieneUbicacion(p)) return 'Sin ubicación';
  return p.ubicacion.estante
    ? `${p.ubicacion.zona} · Estante ${p.ubicacion.estante}`
    : p.ubicacion.zona;
}

export function quedanPocas(p: Producto): boolean {
  return p.unidades > 0 && p.unidades <= POCAS_PIEZAS;
}

/** 'Agotado', 'Quedan 2' o '' cuando hay suficientes. */
export function avisoExistencias(p: Producto): string {
  if (p.unidades === 0) return 'Agotado';
  if (quedanPocas(p)) return p.unidades === 1 ? 'Queda 1' : `Quedan ${p.unidades}`;
  return '';
}
