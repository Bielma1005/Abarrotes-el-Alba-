from fastapi.middleware.cors import CORSMiddleware

from app.core.config import ORIGENES_FRONTEND


def configurar_cors(app):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ORIGENES_FRONTEND,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
