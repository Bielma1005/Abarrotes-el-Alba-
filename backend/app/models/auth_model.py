from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Credenciales(BaseModel):
    usuario: str = Field(..., min_length=1, max_length=60)
    contrasena: str = Field(..., min_length=1, max_length=128)


class CambioContrasena(BaseModel):
    contrasena_actual: str = Field(..., min_length=1, max_length=128)
    contrasena_nueva: str = Field(..., min_length=12, max_length=128)


class UsuarioCrear(BaseModel):
    usuario: str = Field(..., min_length=3, max_length=60, pattern=r"^[a-zA-Z0-9._-]+$")
    nombre: str = Field(..., min_length=1, max_length=100)
    contrasena_temporal: str = Field(..., min_length=12, max_length=128)

    @field_validator("usuario", "nombre", mode="before")
    @classmethod
    def quitar_espacios_exteriores(cls, valor: object) -> object:
        return valor.strip() if isinstance(valor, str) else valor


class ContrasenaTemporal(BaseModel):
    contrasena_temporal: str = Field(..., min_length=12, max_length=128)


class UsuarioPublico(BaseModel):
    id: int
    usuario: str
    nombre: str
    rol: Literal["encargado", "empleado"]
    activo: bool
    debe_cambiar_contrasena: bool
    creado_en: datetime


class Sesion(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    usuario: UsuarioPublico


class CambiarEstadoUsuario(BaseModel):
    activo: bool


class CambioUbicacionHistorial(BaseModel):
    id: int
    producto_id: int
    nombre_usuario: str
    zona_anterior: str
    estante_anterior: int | None
    zona_nueva: str
    estante_nuevo: int | None
    cambiado_en: datetime
