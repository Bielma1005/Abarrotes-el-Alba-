from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, computed_field


class Seccion(str, Enum):
    ABARROTES = "abarrotes"
    FERRETERIA = "ferreteria"
    ROPA = "ropa"
    MEZCAL = "mezcal"
    TIPICOS = "tipicos"


class Ubicacion(BaseModel):
    zona: str = Field(..., min_length=1, examples=["Pasillo 1"])
    estante: int | None = Field(None, ge=1, examples=[2])


class Producto(BaseModel):
    id: int
    nombre: str
    marca: str
    presentacion: str
    seccion: Seccion
    categoria: str
    precio_venta: float
    unidades: int
    ubicacion: Ubicacion
    imagen: str | None = None
    ubicacion_actualizada: datetime | None = None

    @computed_field
    @property
    def disponible(self) -> bool:
        return self.unidades > 0


class UbicacionUpdate(Ubicacion):
    pass


class ProductoCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=80)
    marca: str = Field("", max_length=60)
    presentacion: str = Field("", max_length=40)
    seccion: Seccion
    categoria: str = Field(..., min_length=1, max_length=40)
    precio_venta: float = Field(..., ge=0)
    unidades: int = Field(0, ge=0)
    ubicacion: Ubicacion | None = None
