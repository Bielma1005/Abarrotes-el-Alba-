import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';

import { AuthService } from '../../../../core/services/auth.service';

@Component({
  selector: 'app-cambiar-contrasena-page',
  templateUrl: './cambiar-contrasena-page.html',
  styleUrl: './cambiar-contrasena-page.scss',
})
export class CambiarContrasenaPage {
  private auth = inject(AuthService);
  private router = inject(Router);

  actual = signal('');
  nueva = signal('');
  confirmar = signal('');
  error = signal('');
  enviando = signal(false);

  guardar() {
    this.error.set('');
    if (this.nueva().length < 12) {
      this.error.set('La nueva contraseña debe tener al menos 12 caracteres.');
      return;
    }
    if (this.nueva() !== this.confirmar()) {
      this.error.set('Las contraseñas nuevas no coinciden.');
      return;
    }

    this.enviando.set(true);
    this.auth.cambiarContrasena(this.actual(), this.nueva()).subscribe({
      next: (sesion) => {
        this.enviando.set(false);
        void this.router.navigateByUrl(sesion.usuario.rol === 'encargado' ? '/administracion' : '/inicio');
      },
      error: (error: { error?: { detail?: string } }) => {
        this.enviando.set(false);
        this.error.set(error.error?.detail ?? 'No se pudo cambiar la contraseña.');
      },
    });
  }
}
