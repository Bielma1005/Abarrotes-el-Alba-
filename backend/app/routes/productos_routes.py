from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, UploadFile

from app.controllers import productos_controller
from app.models.producto_model import Producto, ProductoCreate, Seccion, UbicacionUpdate
from app.routes.auth_routes import usuario_con_contrasena_actualizada

router = APIRouter()


@router.get("/", response_model=list[Producto])
def obtener_productos(
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
    seccion: Seccion | None = Query(None, description="Filtrar por sección"),
    categoria: str | None = Query(None, description="Filtrar por categoría"),
    buscar: str | None = Query(None, description="Buscar por nombre, marca o presentación"),
):
    return productos_controller.listar_productos(seccion, categoria, buscar)


@router.post("/", response_model=Producto, status_code=201)
def registrar_producto(
    datos: ProductoCreate,
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
):
    return productos_controller.registrar_producto(datos)


@router.get("/categorias", response_model=list[str])
def obtener_categorias(
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
    seccion: Seccion | None = None,
):
    return productos_controller.listar_categorias(seccion)


@router.get("/zonas", response_model=list[str])
def obtener_zonas(_: Annotated[dict, Depends(usuario_con_contrasena_actualizada)]):
    return productos_controller.listar_zonas()


@router.get("/{producto_id}", response_model=Producto)
def obtener_producto(
    producto_id: int,
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
):
    return productos_controller.buscar_producto(producto_id)


@router.put("/{producto_id}/ubicacion", response_model=Producto)
def cambiar_ubicacion(
    producto_id: int,
    datos: UbicacionUpdate,
    usuario: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
):
    return productos_controller.mover_producto(producto_id, datos, usuario)


@router.post("/{producto_id}/imagen", response_model=Producto)
async def subir_imagen(
    producto_id: int,
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
    archivo: UploadFile = File(...),
):
    return await productos_controller.subir_imagen(producto_id, archivo)


@router.delete("/{producto_id}/imagen", response_model=Producto)
def quitar_imagen(
    producto_id: int,
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
):
    return productos_controller.quitar_imagen(producto_id)
