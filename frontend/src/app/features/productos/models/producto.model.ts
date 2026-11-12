export type Seccion = 'abarrotes' | 'ferreteria' | 'ropa' | 'mezcal' | 'tipicos';

export interface Ubicacion {
  zona: string;
  estante: number | null;
}

export interface Producto {
  id: number;
  nombre: string;
  marca: string;
  presentacion: string;
  seccion: Seccion;
  categoria: string;
  precio_venta: number;
  unidades: number;
  ubicacion: Ubicacion;
  imagen: string | null;
  ubicacion_actualizada: string | null;
  disponible: boolean;
}

/** Datos que se mandan al registrar un producto nuevo. */
export interface ProductoNuevo {
  nombre: string;
  marca: string;
  presentacion: string;
  seccion: Seccion;
  categoria: string;
  precio_venta: number;
  unidades: number;
  ubicacion: Ubicacion;
}

/** Texto que usa el backend cuando un producto no tiene lugar. */
export const SIN_UBICACION = 'Sin asignar';

/** Secciones de la tienda, en el orden en que se muestran. */
export const SECCIONES: { valor: Seccion; nombre: string }[] = [
  { valor: 'abarrotes', nombre: 'Abarrotes' },
  { valor: 'ferreteria', nombre: 'Ferretería' },
  { valor: 'ropa', nombre: 'Ropa' },
  { valor: 'mezcal', nombre: 'Mezcal' },
  { valor: 'tipicos', nombre: 'Típicos del Istmo' },
];
