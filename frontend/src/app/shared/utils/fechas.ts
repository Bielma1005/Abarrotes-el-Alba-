/** Convierte una fecha en un texto corto: 'hace 5 min', 'ayer', '3 nov'. */
export function haceCuanto(fecha: string | null): string {
  if (!fecha) return '';

  const minutos = Math.floor((Date.now() - new Date(fecha).getTime()) / 60000);

  if (minutos < 1) return 'hace un momento';
  if (minutos < 60) return `hace ${minutos} min`;

  const horas = Math.floor(minutos / 60);
  if (horas < 24) return `hace ${horas} h`;

  const dias = Math.floor(horas / 24);
  if (dias === 1) return 'ayer';
  if (dias < 7) return `hace ${dias} días`;

  return new Date(fecha).toLocaleDateString('es-MX', { day: 'numeric', month: 'short' });
}
