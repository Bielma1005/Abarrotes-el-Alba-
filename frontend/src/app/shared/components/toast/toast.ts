import { Component, inject } from '@angular/core';

import { AvisosService } from '../../../core/services/avisos.service';

@Component({
  selector: 'app-toast',
  imports: [],
  templateUrl: './toast.html',
  styleUrl: './toast.scss',
})
export class Toast {
  avisos = inject(AvisosService);
}
