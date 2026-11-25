from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.models.auth_model import (
    CambiarEstadoUsuario,
    CambioContrasena,
    CambioUbicacionHistorial,
    Credenciales,
    ContrasenaTemporal,
    Sesion,
    UsuarioCrear,
    UsuarioPublico,
)
from app.services import auth_service, productos_service

router = APIRouter()
bearer = HTTPBearer(auto_error=False)


def usuario_actual(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> dict:
    if not credenciales:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inicia sesión para continuar.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return auth_service.obtener_usuario_token(credenciales.credentials)


def usuario_con_contrasena_actualizada(usuario: Annotated[dict, Depends(usuario_actual)]) -> dict:
    if usuario["debe_cambiar_contrasena"]:
        raise HTTPException(status_code=403, detail="Debes cambiar tu contraseña para continuar.")
    return usuario


def encargado_actual(usuario: Annotated[dict, Depends(usuario_con_contrasena_actualizada)]) -> dict:
    if usuario["rol"] != "encargado":
        raise HTTPException(status_code=403, detail="Esta opción es solo para el encargado.")
    return usuario


@router.post("/login", response_model=Sesion)
def iniciar_sesion(datos: Credenciales):
    return auth_service.iniciar_sesion(datos.usuario, datos.contrasena)


@router.get("/me", response_model=UsuarioPublico)
def obtener_sesion(usuario: Annotated[dict, Depends(usuario_actual)]):
    return usuario


@router.post("/cambiar-contrasena", response_model=Sesion)
def cambiar_contrasena(
    datos: CambioContrasena,
    usuario: Annotated[dict, Depends(usuario_actual)],
):
    return auth_service.cambiar_contrasena(
        usuario["id"],
        datos.contrasena_actual,
        datos.contrasena_nueva,
    )


@router.get("/usuarios", response_model=list[UsuarioPublico])
def listar_usuarios(_: Annotated[dict, Depends(encargado_actual)]):
    return auth_service.listar_usuarios()


@router.post("/usuarios", response_model=UsuarioPublico, status_code=201)
def crear_empleado(
    datos: UsuarioCrear,
    _: Annotated[dict, Depends(encargado_actual)],
):
    return auth_service.crear_empleado(datos.usuario, datos.nombre, datos.contrasena_temporal)


@router.patch("/usuarios/{usuario_id}", response_model=UsuarioPublico)
def actualizar_estado_usuario(
    usuario_id: int,
    datos: CambiarEstadoUsuario,
    encargado: Annotated[dict, Depends(encargado_actual)],
):
    return auth_service.cambiar_estado_usuario(usuario_id, datos.activo, encargado["id"])


@router.post("/usuarios/{usuario_id}/contrasena", response_model=UsuarioPublico)
def restablecer_contrasena(
    usuario_id: int,
    datos: ContrasenaTemporal,
    _: Annotated[dict, Depends(encargado_actual)],
):
    return auth_service.restablecer_contrasena(usuario_id, datos.contrasena_temporal)


@router.get("/historial/{producto_id}", response_model=list[CambioUbicacionHistorial])
def historial_producto(
    producto_id: int,
    _: Annotated[dict, Depends(usuario_con_contrasena_actualizada)],
    limite: int = Query(20, ge=1, le=100),
):
    productos_service.obtener_producto_por_id(producto_id)
    return auth_service.historial_ubicacion(producto_id, limite)
