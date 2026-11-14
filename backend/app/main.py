from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import CARPETA_STATIC
from app.core.cors import configurar_cors
from app.routes.auth_routes import router as auth_router
from app.routes.productos_routes import router as productos_router
from app.services import auth_service, productos_service


@asynccontextmanager
async def lifespan(_: FastAPI):
    auth_service.inicializar()
    productos_service.aplicar_ubicaciones_guardadas()
    yield

app = FastAPI(
    title="API El Alba Abarrotes",
    description="Consulta de productos, administración de cuentas e historial de ubicaciones.",
    version="1.0.0",
    lifespan=lifespan,
)

configurar_cors(app)

app.include_router(auth_router, prefix="/auth", tags=["Acceso y cuentas"])
app.include_router(productos_router, prefix="/productos", tags=["Productos"])

# Sirve las fotos: /imagenes/productos/5.jpg -> app/static/productos/5.jpg
app.mount("/imagenes", StaticFiles(directory=CARPETA_STATIC), name="imagenes")


@app.get("/")
def inicio():
    return {"mensaje": "API de El Alba funcionando correctamente"}
