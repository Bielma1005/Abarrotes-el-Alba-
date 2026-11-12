import { Injectable, signal } from '@angular/core';

export interface Aviso {
  texto: string;
  tipo: 'exito' | 'error';
}

/** Mensajes cortos que aparecen abajo de la pantalla después de una acción. */
@Injectable({
  providedIn: 'root',
})
export class AvisosService {
  aviso = signal<Aviso | null>(null);

  private temporizador?: ReturnType<typeof setTimeout>;

  exito(texto: string) {
    this.mostrar({ texto, tipo: 'exito' });
  }

  error(texto: string) {
    this.mostrar({ texto, tipo: 'error' });
  }

  cerrar() {
    clearTimeout(this.temporizador);
    this.aviso.set(null);
  }

  private mostrar(aviso: Aviso) {
    clearTimeout(this.temporizador);
    this.aviso.set(aviso);
    this.temporizador = setTimeout(() => this.aviso.set(null), 3500);
  }
}
