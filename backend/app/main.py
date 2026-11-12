from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import CARPETA_STATIC
from app.core.cors import configurar_cors
from app.routes.productos_routes import router as productos_router

app = FastAPI(
    title="API El Alba Abarrotes",
    description="Consulta de precios, existencias y ubicación de productos.",
    version="1.0.0",
)

configurar_cors(app)

app.include_router(productos_router, prefix="/productos", tags=["Productos"])

# Sirve las fotos: /imagenes/productos/5.jpg -> app/static/productos/5.jpg
app.mount("/imagenes", StaticFiles(directory=CARPETA_STATIC), name="imagenes")


@app.get("/")
def inicio():
    return {"mensaje": "API de El Alba funcionando correctamente"}
