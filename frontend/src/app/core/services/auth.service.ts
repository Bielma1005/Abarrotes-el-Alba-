import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { computed, inject, Injectable, signal } from '@angular/core';
import { firstValueFrom, Observable, tap } from 'rxjs';

import { environment } from '../../../environments/environment';
import { AvisosService } from './avisos.service';

export interface Usuario {
  id: number;
  usuario: string;
  nombre: string;
  rol: 'encargado' | 'empleado';
  activo: boolean;
  debe_cambiar_contrasena: boolean;
  creado_en: string;
}

export interface Sesion {
  access_token: string;
  token_type: 'bearer';
  usuario: Usuario;
}

export interface CambioUbicacionHistorial {
  id: number;
  producto_id: number;
  nombre_usuario: string;
  zona_anterior: string;
  estante_anterior: number | null;
  zona_nueva: string;
  estante_nuevo: number | null;
  cambiado_en: string;
}

export interface UsuarioNuevo {
  usuario: string;
  nombre: string;
  contrasena_temporal: string;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private avisos = inject(AvisosService);
  private apiUrl = `${environment.apiUrl}/auth`;

  token = signal<string | null>(this.leerToken());
  usuario = signal<Usuario | null>(null);
  inicializado = signal(false);
  autenticado = computed(() => !!this.token() && !!this.usuario());

  private inicializacion?: Promise<void>;

  inicializar(): Promise<void> {
    if (this.inicializacion) return this.inicializacion;
    const token = this.token();
    if (!token) {
      this.inicializado.set(true);
      this.inicializacion = Promise.resolve();
      return this.inicializacion;
    }

    this.inicializacion = firstValueFrom(this.http.get<Usuario>(`${this.apiUrl}/me`))
      .then((usuario) => this.usuario.set(usuario))
      .catch((error: unknown) => {
        this.usuario.set(null);
        if (error instanceof HttpErrorResponse && error.status === 401) this.cerrarSesion();
      })
      .finally(() => this.inicializado.set(true));

    return this.inicializacion;
  }

  iniciarSesion(usuario: string, contrasena: string): Observable<Sesion> {
    return this.http
      .post<Sesion>(`${this.apiUrl}/login`, { usuario, contrasena })
      .pipe(tap((sesion) => this.guardarSesion(sesion)));
  }

  cambiarContrasena(contrasenaActual: string, contrasenaNueva: string): Observable<Sesion> {
    return this.http
      .post<Sesion>(`${this.apiUrl}/cambiar-contrasena`, {
        contrasena_actual: contrasenaActual,
        contrasena_nueva: contrasenaNueva,
      })
      .pipe(tap((sesion) => this.guardarSesion(sesion)));
  }

  listarUsuarios(): Observable<Usuario[]> {
    return this.http.get<Usuario[]>(`${this.apiUrl}/usuarios`);
  }

  crearEmpleado(datos: UsuarioNuevo): Observable<Usuario> {
    return this.http.post<Usuario>(`${this.apiUrl}/usuarios`, datos);
  }

  restablecerContrasena(id: number, contrasenaTemporal: string): Observable<Usuario> {
    return this.http.post<Usuario>(`${this.apiUrl}/usuarios/${id}/contrasena`, {
      contrasena_temporal: contrasenaTemporal,
    });
  }

  cambiarEstadoUsuario(id: number, activo: boolean): Observable<Usuario> {
    return this.http.patch<Usuario>(`${this.apiUrl}/usuarios/${id}`, { activo });
  }

  historialProducto(id: number): Observable<CambioUbicacionHistorial[]> {
    return this.http.get<CambioUbicacionHistorial[]>(`${this.apiUrl}/historial/${id}`);
  }

  cerrarSesion() {
    try {
      localStorage.removeItem('el-alba-access-token');
    } catch {
      this.avisos.error('El navegador no permitió borrar la sesión guardada en este dispositivo.');
    } finally {
      this.token.set(null);
      this.usuario.set(null);
      this.inicializado.set(true);
      this.inicializacion = undefined;
    }
  }

  private guardarSesion(sesion: Sesion) {
    localStorage.setItem('el-alba-access-token', sesion.access_token);
    this.token.set(sesion.access_token);
    this.usuario.set(sesion.usuario);
    this.inicializado.set(true);
    this.inicializacion = Promise.resolve();
  }

  private leerToken(): string | null {
    try {
      return localStorage.getItem('el-alba-access-token');
    } catch {
      this.avisos.error('El navegador no permitió leer la sesión guardada en este dispositivo.');
      return null;
    }
  }
}
