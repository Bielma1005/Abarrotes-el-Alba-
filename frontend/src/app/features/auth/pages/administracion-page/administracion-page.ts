import { Component, inject, signal } from '@angular/core';

import { AuthService, Usuario, UsuarioNuevo } from '../../../../core/services/auth.service';

@Component({
  selector: 'app-administracion-page',
  templateUrl: './administracion-page.html',
  styleUrl: './administracion-page.scss',
})
export class AdministracionPage {
  private auth = inject(AuthService);

  usuarios = signal<Usuario[]>([]);
  nombre = signal('');
  usuario = signal('');
  contrasenaTemporal = signal('');
  restablecerId = signal<number | null>(null);
  credencialCreada = signal<{ usuario: string; contrasena: string } | null>(null);
  error = signal('');
  cargando = signal(false);
  guardando = signal(false);

  constructor() {
    this.cargarUsuarios();
  }

  cargarUsuarios() {
    this.cargando.set(true);
    this.error.set('');
    this.auth.listarUsuarios().subscribe({
      next: (usuarios) => {
        this.usuarios.set(usuarios);
        this.cargando.set(false);
      },
      error: (error: { error?: { detail?: string } }) => {
        this.cargando.set(false);
        this.error.set(error.error?.detail ?? 'No se pudo cargar la lista de cuentas.');
      },
    });
  }

  crearEmpleado() {
    this.error.set('');
    if (this.contrasenaTemporal().length < 12) {
      this.error.set('La contraseña temporal debe tener al menos 12 caracteres.');
      return;
    }

    const datos: UsuarioNuevo = {
      usuario: this.usuario().trim(),
      nombre: this.nombre().trim(),
      contrasena_temporal: this.contrasenaTemporal(),
    };
    this.guardando.set(true);
    this.auth.crearEmpleado(datos).subscribe({
      next: (empleado) => {
        this.guardando.set(false);
        this.credencialCreada.set({
          usuario: empleado.usuario,
          contrasena: datos.contrasena_temporal,
        });
        this.nombre.set('');
        this.usuario.set('');
        this.contrasenaTemporal.set('');
        this.cargarUsuarios();
      },
      error: (error: { error?: { detail?: string } }) => {
        this.guardando.set(false);
        this.error.set(error.error?.detail ?? 'No se pudo crear la cuenta.');
      },
    });
  }

  cambiarEstado(usuario: Usuario) {
    this.error.set('');
    this.auth.cambiarEstadoUsuario(usuario.id, !usuario.activo).subscribe({
      next: (actualizado) => {
        this.usuarios.update((lista) =>
          lista.map((item) => (item.id === actualizado.id ? actualizado : item))
        );
      },
      error: (error: { error?: { detail?: string } }) => {
        this.error.set(error.error?.detail ?? 'No se pudo actualizar la cuenta.');
      },
    });
  }

  mostrarRestablecimiento(usuario: Usuario) {
    this.error.set('');
    this.credencialCreada.set(null);
    this.restablecerId.set(usuario.id);
    this.contrasenaTemporal.set('');
  }

  cancelarRestablecimiento() {
    this.restablecerId.set(null);
    this.contrasenaTemporal.set('');
  }

  restablecer(usuario: Usuario) {
    this.error.set('');
    if (this.contrasenaTemporal().length < 12) {
      this.error.set('La contraseña temporal debe tener al menos 12 caracteres.');
      return;
    }

    const contrasena = this.contrasenaTemporal();
    this.guardando.set(true);
    this.auth.restablecerContrasena(usuario.id, contrasena).subscribe({
      next: (actualizado) => {
        this.guardando.set(false);
        this.usuarios.update((lista) =>
          lista.map((item) => (item.id === actualizado.id ? actualizado : item))
        );
        this.credencialCreada.set({ usuario: actualizado.usuario, contrasena });
        this.cancelarRestablecimiento();
      },
      error: (error: { error?: { detail?: string } }) => {
        this.guardando.set(false);
        this.error.set(error.error?.detail ?? 'No se pudo restablecer la contraseña.');
      },
    });
  }
}
