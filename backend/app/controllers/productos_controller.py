from fastapi import UploadFile

from app.models.producto_model import Producto, ProductoCreate, Seccion, UbicacionUpdate
from app.services import imagenes_service, productos_service


def listar_productos(
    seccion: Seccion | None,
    categoria: str | None,
    buscar: str | None,
) -> list[Producto]:
    return productos_service.obtener_productos(seccion, categoria, buscar)


def buscar_producto(producto_id: int) -> Producto:
    return productos_service.obtener_producto_por_id(producto_id)


def registrar_producto(datos: ProductoCreate) -> Producto:
    return productos_service.crear_producto(datos)


def mover_producto(producto_id: int, datos: UbicacionUpdate, usuario: dict) -> Producto:
    return productos_service.actualizar_ubicacion(producto_id, datos, usuario)


def listar_categorias(seccion: Seccion | None) -> list[str]:
    return productos_service.obtener_categorias(seccion)


def listar_zonas() -> list[str]:
    return productos_service.obtener_zonas()


async def subir_imagen(producto_id: int, archivo: UploadFile) -> Producto:
    productos_service.obtener_producto_por_id(producto_id)  # 404 si no existe
    await imagenes_service.guardar_imagen(producto_id, archivo)
    return productos_service.obtener_producto_por_id(producto_id)


def quitar_imagen(producto_id: int) -> Producto:
    productos_service.obtener_producto_por_id(producto_id)
    imagenes_service.eliminar_imagen(producto_id)
    return productos_service.obtener_producto_por_id(producto_id)
