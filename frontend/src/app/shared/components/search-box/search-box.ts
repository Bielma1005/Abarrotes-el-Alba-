import { Component, input, OnDestroy, output } from '@angular/core';

@Component({
  selector: 'app-search-box',
  imports: [],
  templateUrl: './search-box.html',
  styleUrl: './search-box.scss',
})
export class SearchBox implements OnDestroy {
  placeholder = input('Buscar...');
  valor = input('');

  /** Se emite mientras se escribe (con una pequeña espera). */
  buscar = output<string>();
  /** Se emite al presionar Enter. */
  enviar = output<string>();

  private temporizador?: ReturnType<typeof setTimeout>;

  alEscribir(texto: string) {
    clearTimeout(this.temporizador);
    this.temporizador = setTimeout(() => this.buscar.emit(texto.trim()), 150);
  }

  alEnviar(texto: string) {
    clearTimeout(this.temporizador);
    this.buscar.emit(texto.trim());
    this.enviar.emit(texto.trim());
  }

  ngOnDestroy() {
    clearTimeout(this.temporizador);
  }
}
