import { Component, inject, signal } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

import { TurnoService } from '../../core/services/turno.service';

@Component({
  selector: 'app-sidebar',
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss',
})
export class Sidebar {
  turno = inject(TurnoService);
  nombre = signal('');

  enlaces = [
    { ruta: '/inicio', texto: 'Inicio' },
    { ruta: '/productos', texto: 'Productos' },
    { ruta: '/ubicaciones', texto: 'Ubicaciones' },
  ];

  actualizarNombre(evento: Event) {
    this.nombre.set((evento.target as HTMLInputElement).value);
  }

  iniciarTurno(evento: SubmitEvent) {
    evento.preventDefault();
    this.turno.iniciar(this.nombre());
  }
}
