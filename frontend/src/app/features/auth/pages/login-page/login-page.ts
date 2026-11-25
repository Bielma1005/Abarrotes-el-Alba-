import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import { AuthService } from '../../../../core/services/auth.service';

@Component({
  selector: 'app-login-page',
  imports: [RouterLink],
  templateUrl: './login-page.html',
  styleUrl: './login-page.scss',
})
export class LoginPage {
  private auth = inject(AuthService);
  private route = inject(ActivatedRoute);
  private router = inject(Router);

  usuario = signal('');
  contrasena = signal('');
  error = signal('');
  enviando = signal(false);

  iniciar() {
    if (this.enviando()) return;
    this.error.set('');
    this.enviando.set(true);

    this.auth.iniciarSesion(this.usuario().trim(), this.contrasena()).subscribe({
      next: (sesion) => {
        this.enviando.set(false);
        const destino = sesion.usuario.debe_cambiar_contrasena
          ? '/cambiar-contrasena'
          : this.destinoSeguro();
        void this.router.navigateByUrl(destino);
      },
      error: (error: { error?: { detail?: string } }) => {
        this.enviando.set(false);
        this.error.set(error.error?.detail ?? 'No se pudo iniciar sesión. Revisa tu conexión.');
      },
    });
  }

  private destinoSeguro(): string {
    const destino = this.route.snapshot.queryParamMap.get('returnUrl');
    return destino?.startsWith('/') && !destino.startsWith('//') ? destino : '/inicio';
  }
}
