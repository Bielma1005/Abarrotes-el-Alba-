from io import BytesIO

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import (
    CARPETA_IMAGENES,
    PESO_MAXIMO_ARCHIVO,
    TAMANO_MAXIMO_IMAGEN,
    URL_IMAGENES,
)


def _ruta_imagen(producto_id: int):
    return CARPETA_IMAGENES / f"{producto_id}.jpg"


def obtener_url_imagen(producto_id: int) -> str | None:
    ruta = _ruta_imagen(producto_id)
    if not ruta.exists():
        return None

    # ?v=... cambia cada vez que se sube una foto nueva,
    # así el navegador no muestra la anterior guardada en caché.
    version = int(ruta.stat().st_mtime)
    return f"{URL_IMAGENES}/{producto_id}.jpg?v={version}"


async def guardar_imagen(producto_id: int, archivo: UploadFile) -> str:
    contenido = await archivo.read()

    if len(contenido) > PESO_MAXIMO_ARCHIVO:
        raise HTTPException(status_code=413, detail="La imagen pesa más de 15 MB")

    try:
        imagen = Image.open(BytesIO(contenido))
        imagen = ImageOps.exif_transpose(imagen)  # corrige fotos giradas del celular
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="El archivo no es una imagen válida")

    imagen = imagen.convert("RGB")
    imagen.thumbnail((TAMANO_MAXIMO_IMAGEN, TAMANO_MAXIMO_IMAGEN))
    imagen.save(_ruta_imagen(producto_id), "JPEG", quality=85)

    return obtener_url_imagen(producto_id)


def eliminar_imagen(producto_id: int) -> None:
    ruta = _ruta_imagen(producto_id)
    if ruta.exists():
        ruta.unlink()
