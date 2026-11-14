import os
from pathlib import Path

from dotenv import load_dotenv

CARPETA_BACKEND = Path(__file__).resolve().parents[2]
load_dotenv(CARPETA_BACKEND / ".env")

# Carpeta donde se guardan las fotos de los productos:
# backend/app/static/productos/
CARPETA_STATIC = Path(__file__).resolve().parent.parent / "static"
CARPETA_IMAGENES = CARPETA_STATIC / "productos"
CARPETA_IMAGENES.mkdir(parents=True, exist_ok=True)

# URL pública desde la que se sirven (ver main.py)
URL_IMAGENES = "/imagenes/productos"

# Las fotos del celular se reducen a este tamaño máximo (en píxeles)
TAMANO_MAXIMO_IMAGEN = 800

# Peso máximo del archivo que se acepta: 15 MB
PESO_MAXIMO_ARCHIVO = 15 * 1024 * 1024

RUTA_BASE_DATOS = Path(
    os.getenv("AUTH_DATABASE_PATH", str(CARPETA_BACKEND / "data" / "el_alba.sqlite3"))
)
CLAVE_JWT = os.getenv("JWT_SECRET_KEY", "")
USUARIO_ADMIN_INICIAL = os.getenv("ADMIN_USERNAME", "").strip()
CONTRASENA_ADMIN_INICIAL = os.getenv("ADMIN_PASSWORD", "")
ORIGENES_FRONTEND = [
    origen.strip()
    for origen in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:4200,http://127.0.0.1:4200",
    ).split(",")
    if origen.strip()
]
