import unicodedata
from datetime import datetime

from fastapi import HTTPException

from app.data.productos_data import productos_db
from app.data.zonas_data import SIN_UBICACION, zonas_db
from app.models.producto_model import Producto, ProductoCreate, Seccion, UbicacionUpdate
from app.services import auth_service, imagenes_service


def _normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita acentos: 'Lácteos' -> 'lacteos'."""
    sin_acentos = unicodedata.normalize("NFD", texto)
    sin_acentos = "".join(c for c in sin_acentos if unicodedata.category(c) != "Mn")
    return sin_acentos.lower().strip()


def _a_producto(registro: dict) -> Producto:
    """Convierte el registro en Producto y le agrega la URL de su foto."""
    return Producto(
        **registro,
        imagen=imagenes_service.obtener_url_imagen(registro["id"]),
    )


def _buscar_registro(producto_id: int) -> dict:
    for producto in productos_db:
        if producto["id"] == producto_id:
            return producto

    raise HTTPException(status_code=404, detail="Producto no encontrado")


def obtener_productos(
    seccion: Seccion | None = None,
    categoria: str | None = None,
    buscar: str | None = None,
) -> list[Producto]:
    resultado = productos_db

    if seccion is not None:
        resultado = [p for p in resultado if p["seccion"] == seccion.value]

    if categoria:
        cat = _normalizar(categoria)
        resultado = [p for p in resultado if _normalizar(p["categoria"]) == cat]

    if buscar:
        texto = _normalizar(buscar)
        resultado = [
            p for p in resultado
            if texto in _normalizar(f'{p["nombre"]} {p["marca"]} {p["presentacion"]}')
        ]

    return [_a_producto(p) for p in resultado]


def obtener_producto_por_id(producto_id: int) -> Producto:
    return _a_producto(_buscar_registro(producto_id))


def actualizar_ubicacion(producto_id: int, datos: UbicacionUpdate, usuario: dict) -> Producto:
    producto = _buscar_registro(producto_id)
    ubicacion_nueva = datos.zona.strip()
    ubicacion_actual = producto["ubicacion"]
    if ubicacion_actual["zona"] == ubicacion_nueva and ubicacion_actual["estante"] == datos.estante:
        return _a_producto(producto)

    actualizado_en = datetime.now().astimezone()

    auth_service.guardar_cambio_ubicacion(
        producto_id,
        usuario,
        ubicacion_actual["zona"],
        ubicacion_actual["estante"],
        ubicacion_nueva,
        datos.estante,
        actualizado_en.isoformat(),
    )

    producto["ubicacion"] = {
        "zona": ubicacion_nueva,
        "estante": datos.estante,
    }
    producto["ubicacion_actualizada"] = actualizado_en

    return _a_producto(producto)


def aplicar_ubicaciones_guardadas() -> None:
    guardadas = auth_service.ubicaciones_guardadas()
    for producto in productos_db:
        ubicacion = guardadas.get(producto["id"])
        if ubicacion:
            producto["ubicacion"] = {"zona": ubicacion["zona"], "estante": ubicacion["estante"]}
            producto["ubicacion_actualizada"] = datetime.fromisoformat(ubicacion["actualizado_en"])


def crear_producto(datos: ProductoCreate) -> Producto:
    nuevo_id = max((p["id"] for p in productos_db), default=0) + 1
    ubicacion = datos.ubicacion or UbicacionUpdate(zona=SIN_UBICACION)

    nuevo = {
        "id": nuevo_id,
        "nombre": datos.nombre.strip(),
        "marca": datos.marca.strip() or "Sin marca",
        "presentacion": datos.presentacion.strip() or "1 pza",
        "seccion": datos.seccion.value,
        "categoria": datos.categoria.strip(),
        "precio_compra": None,
        "precio_venta": datos.precio_venta,
        "unidades": datos.unidades,
        "ubicacion": {"zona": ubicacion.zona.strip(), "estante": ubicacion.estante},
        "ubicacion_actualizada": datetime.now().astimezone(),
    }
    productos_db.append(nuevo)

    return _a_producto(nuevo)


def obtener_categorias(seccion: Seccion | None = None) -> list[str]:
    productos = productos_db
    if seccion is not None:
        productos = [p for p in productos if p["seccion"] == seccion.value]

    return sorted({p["categoria"] for p in productos})


def obtener_zonas() -> list[str]:
    """Zonas de la tienda, más cualquier otra que ya se haya escrito a mano."""
    usadas = {p["ubicacion"]["zona"] for p in productos_db}
    extras = sorted(usadas - set(zonas_db) - {SIN_UBICACION})
    return zonas_db + extras
