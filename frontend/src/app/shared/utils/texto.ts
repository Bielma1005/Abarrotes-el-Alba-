/** Minúsculas y sin acentos: 'Lácteos' -> 'lacteos'. Sirve para buscar. */
export function normalizar(texto: string): string {
  return texto
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .trim();
}

/** 'Higiene y bebé' -> 'higiene-y-bebe'. Sirve para nombres de archivo. */
export function aSlug(texto: string): string {
  return normalizar(texto).replace(/\s+/g, '-');
}
