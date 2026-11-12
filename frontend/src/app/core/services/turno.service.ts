import { Injectable, inject, signal } from '@angular/core';

import { AvisosService } from './avisos.service';

const CLAVE_TURNO = 'el-alba-persona-en-turno';

@Injectable({
  providedIn: 'root',
})
export class TurnoService {
  private avisos = inject(AvisosService);
  persona = signal(this.leerPersona());

  iniciar(nombre: string) {
    const persona = nombre.trim();
    if (!persona) {
      this.avisos.error('Escribe el nombre de quien inicia el turno.');
      return;
    }

    try {
      localStorage.setItem(CLAVE_TURNO, persona);
      this.persona.set(persona);
    } catch {
      this.avisos.error('No se pudo guardar el turno en este dispositivo.');
    }
  }

  cerrar() {
    try {
      localStorage.removeItem(CLAVE_TURNO);
      this.persona.set(null);
    } catch {
      this.avisos.error('No se pudo cerrar el turno en este dispositivo.');
    }
  }

  private leerPersona(): string | null {
    try {
      return localStorage.getItem(CLAVE_TURNO);
    } catch {
      this.avisos.error('No se pudo leer el turno guardado en este dispositivo.');
      return null;
    }
  }
}
