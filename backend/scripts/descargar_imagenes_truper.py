"""
Descarga las fotos oficiales de los productos de ferretería (Truper, Pretul, Volteck)
desde la página de Truper, usando el código que viene en las remisiones.

Uso (desde la carpeta backend, con el venv activo):

    python scripts/descargar_imagenes_truper.py            # descarga las que falten
    python scripts/descargar_imagenes_truper.py --forzar   # reemplaza también las existentes

Las fotos se guardan en app/static/productos/<id>.jpg, igual que las que se suben desde
la app. Al final crea reporte_imagenes_truper.csv con el resultado de cada producto.

Las fotos son de Truper; úsalas solo dentro de la app de la tienda.
"""

import csv
import sys
import time
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageOps, UnidentifiedImageError  # noqa: E402

from app.core.config import CARPETA_IMAGENES, TAMANO_MAXIMO_IMAGEN  # noqa: E402
from app.data.productos_data import productos_db  # noqa: E402

BASE = "https://www.truper.com/media/import/imagenes/"
AGENTE = "Mozilla/5.0 (ElAlbaAbarrotes; proyecto escolar)"
ESPERA_SEGUNDOS = 1


def urls_posibles(producto: dict) -> list[str]:
    """Truper guarda la foto con el código numérico o con la clave; se prueban las dos."""
    nombres = []
    for valor in (producto.get("codigo_proveedor"), producto.get("clave_proveedor")):
        if valor:
            nombres += [valor, valor.upper(), valor.lower()]
    vistos, urls = set(), []
    for n in nombres:
        for ext in ("jpg", "png"):
            url = f"{BASE}{quote(n, safe='')}.{ext}"
            if url not in vistos:
                vistos.add(url)
                urls.append(url)
    return urls


def descargar_imagen(url: str) -> Image.Image | None:
    try:
        with urlopen(Request(url, headers={"User-Agent": AGENTE}), timeout=20) as r:
            contenido = r.read()
        imagen = Image.open(BytesIO(contenido))
        imagen.load()
        return imagen
    except (HTTPError, URLError, UnidentifiedImageError, OSError):
        return None


def guardar(imagen: Image.Image, destino: Path) -> None:
    imagen = ImageOps.exif_transpose(imagen)
    if imagen.mode in ("RGBA", "LA", "P"):
        # Las fotos con fondo transparente se ponen sobre blanco
        fondo = Image.new("RGB", imagen.size, "white")
        imagen = imagen.convert("RGBA")
        fondo.paste(imagen, mask=imagen.split()[-1])
        imagen = fondo
    imagen = imagen.convert("RGB")
    imagen.thumbnail((TAMANO_MAXIMO_IMAGEN, TAMANO_MAXIMO_IMAGEN))
    imagen.save(destino, "JPEG", quality=85)


def main() -> None:
    forzar = "--forzar" in sys.argv
    productos = [p for p in productos_db if p.get("codigo_proveedor") or p.get("clave_proveedor")]
    if not productos:
        print("No hay productos con código de proveedor en productos_data.py")
        return

    reporte = []
    for i, p in enumerate(productos, 1):
        destino = CARPETA_IMAGENES / f'{p["id"]}.jpg'
        etiqueta = f'[{i}/{len(productos)}] {p["nombre"]} ({p.get("clave_proveedor", "")})'

        if destino.exists() and not forzar:
            print(f"{etiqueta}: ya tiene foto, se deja igual")
            reporte.append([p["id"], p["nombre"], p.get("codigo_proveedor", ""), "ya tenía foto", ""])
            continue

        encontrada = None
        for url in urls_posibles(p):
            imagen = descargar_imagen(url)
            if imagen is not None:
                guardar(imagen, destino)
                encontrada = url
                break
            time.sleep(0.3)

        if encontrada:
            print(f"{etiqueta}: OK")
            reporte.append([p["id"], p["nombre"], p.get("codigo_proveedor", ""), "descargada", encontrada])
        else:
            print(f"{etiqueta}: no se encontró")
            reporte.append([p["id"], p["nombre"], p.get("codigo_proveedor", ""), "no encontrada", ""])
        time.sleep(ESPERA_SEGUNDOS)

    archivo = Path(__file__).resolve().parent.parent / "reporte_imagenes_truper.csv"
    with open(archivo, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "producto", "código Truper", "resultado", "url"])
        w.writerows(reporte)

    n = sum(1 for r in reporte if r[3] == "descargada")
    print(f"\nListo: {n} fotos nuevas de {len(productos)}. Revisa reporte_imagenes_truper.csv.")
    if n == 0:
        print("Si no bajó ninguna, abre en el navegador una de las direcciones de prueba:")
        print(f"  {urls_posibles(productos[0])[0]}")
        print("Si no muestra una foto, Truper cambió la dirección; avísame y lo ajusto.")


if __name__ == "__main__":
    main()
