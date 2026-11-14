import sqlite3
import secrets
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Iterator

import jwt
from fastapi import HTTPException, status
from pwdlib import PasswordHash

from app.core.config import (
    CLAVE_JWT,
    CONTRASENA_ADMIN_INICIAL,
    RUTA_BASE_DATOS,
    USUARIO_ADMIN_INICIAL,
)

_hash_contrasenas = PasswordHash.recommended()
_hash_inexistente = _hash_contrasenas.hash(secrets.token_urlsafe(32))
_ALGORITMO = "HS256"
_DURACION_SESION = timedelta(hours=12)


@contextmanager
def conexion() -> Iterator[sqlite3.Connection]:
    RUTA_BASE_DATOS.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(RUTA_BASE_DATOS, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def inicializar() -> None:
    if not CLAVE_JWT or len(CLAVE_JWT) < 32:
        raise RuntimeError("Configura JWT_SECRET_KEY con al menos 32 caracteres en backend/.env.")

    with conexion() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL UNIQUE COLLATE NOCASE,
                nombre TEXT NOT NULL,
                hash_contrasena TEXT NOT NULL,
                rol TEXT NOT NULL CHECK (rol IN ('encargado', 'empleado')),
                activo INTEGER NOT NULL DEFAULT 1,
                debe_cambiar_contrasena INTEGER NOT NULL DEFAULT 1,
                version_sesion INTEGER NOT NULL DEFAULT 0,
                creado_en TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS cambios_ubicacion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
                nombre_usuario TEXT NOT NULL,
                zona_anterior TEXT NOT NULL,
                estante_anterior INTEGER,
                zona_nueva TEXT NOT NULL,
                estante_nuevo INTEGER,
                cambiado_en TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_cambios_producto
                ON cambios_ubicacion(producto_id, cambiado_en DESC);
            CREATE TABLE IF NOT EXISTS ubicaciones_guardadas (
                producto_id INTEGER PRIMARY KEY,
                zona TEXT NOT NULL,
                estante INTEGER,
                actualizado_en TEXT NOT NULL
            );
            """
        )

        usuarios = db.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
        if usuarios == 0:
            if not USUARIO_ADMIN_INICIAL or len(CONTRASENA_ADMIN_INICIAL) < 12:
                raise RuntimeError(
                    "Configura ADMIN_USERNAME y una ADMIN_PASSWORD de al menos "
                    "12 caracteres en backend/.env antes de iniciar el servidor."
                )
            db.execute(
                """
                INSERT INTO usuarios
                    (usuario, nombre, hash_contrasena, rol, debe_cambiar_contrasena, creado_en)
                VALUES (?, ?, ?, 'encargado', 1, ?)
                """,
                (
                    USUARIO_ADMIN_INICIAL,
                    USUARIO_ADMIN_INICIAL,
                    _hash_contrasenas.hash(CONTRASENA_ADMIN_INICIAL),
                    _ahora(),
                ),
            )


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _usuario_publico(registro: sqlite3.Row) -> dict:
    return {
        "id": registro["id"],
        "usuario": registro["usuario"],
        "nombre": registro["nombre"],
        "rol": registro["rol"],
        "activo": bool(registro["activo"]),
        "debe_cambiar_contrasena": bool(registro["debe_cambiar_contrasena"]),
        "creado_en": registro["creado_en"],
    }


def crear_token(registro: sqlite3.Row) -> str:
    ahora = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": str(registro["id"]),
            "ver": registro["version_sesion"],
            "iat": ahora,
            "exp": ahora + _DURACION_SESION,
        },
        CLAVE_JWT,
        algorithm=_ALGORITMO,
    )


def crear_sesion(registro: sqlite3.Row) -> dict:
    return {"access_token": crear_token(registro), "usuario": _usuario_publico(registro)}


def iniciar_sesion(usuario: str, contrasena: str) -> dict:
    with conexion() as db:
        registro = db.execute(
            "SELECT * FROM usuarios WHERE usuario = ? COLLATE NOCASE",
            (usuario.strip(),),
        ).fetchone()
        contrasena_valida = _hash_contrasenas.verify(
            contrasena,
            registro["hash_contrasena"] if registro else _hash_inexistente,
        )
        if (
            not registro
            or not registro["activo"]
            or not contrasena_valida
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Usuario o contraseña incorrectos.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return crear_sesion(registro)


def obtener_usuario_token(token: str) -> dict:
    try:
        contenido = jwt.decode(token, CLAVE_JWT, algorithms=[_ALGORITMO])
        usuario_id = int(contenido["sub"])
        version = int(contenido["ver"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no es válida o expiró.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    with conexion() as db:
        registro = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        if not registro or not registro["activo"] or registro["version_sesion"] != version:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="La sesión ya no está activa.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return _usuario_publico(registro)


def cambiar_contrasena(usuario_id: int, actual: str, nueva: str) -> dict:
    with conexion() as db:
        registro = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        if not registro or not _hash_contrasenas.verify(actual, registro["hash_contrasena"]):
            raise HTTPException(status_code=400, detail="La contraseña actual no es correcta.")
        if actual == nueva:
            raise HTTPException(
                status_code=400,
                detail="La nueva contraseña debe ser diferente a la actual.",
            )
        db.execute(
            """
            UPDATE usuarios
            SET hash_contrasena = ?, debe_cambiar_contrasena = 0, version_sesion = version_sesion + 1
            WHERE id = ?
            """,
            (_hash_contrasenas.hash(nueva), usuario_id),
        )
        actualizado = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return crear_sesion(actualizado)


def listar_usuarios() -> list[dict]:
    with conexion() as db:
        registros = db.execute(
            "SELECT * FROM usuarios ORDER BY CASE rol WHEN 'encargado' THEN 0 ELSE 1 END, nombre COLLATE NOCASE"
        ).fetchall()
        return [_usuario_publico(registro) for registro in registros]


def crear_empleado(usuario: str, nombre: str, contrasena_temporal: str) -> dict:
    with conexion() as db:
        try:
            cursor = db.execute(
                """
                INSERT INTO usuarios
                    (usuario, nombre, hash_contrasena, rol, debe_cambiar_contrasena, creado_en)
                VALUES (?, ?, ?, 'empleado', 1, ?)
                """,
                (
                    usuario.strip(),
                    nombre.strip(),
                    _hash_contrasenas.hash(contrasena_temporal),
                    _ahora(),
                ),
            )
        except sqlite3.IntegrityError:
            raise HTTPException(status_code=409, detail="Ese nombre de usuario ya existe.")
        registro = db.execute("SELECT * FROM usuarios WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return _usuario_publico(registro)


def cambiar_estado_usuario(usuario_id: int, activo: bool, administrador_id: int) -> dict:
    if usuario_id == administrador_id and not activo:
        raise HTTPException(status_code=400, detail="No puedes desactivar tu propia cuenta.")
    with conexion() as db:
        cursor = db.execute(
            "UPDATE usuarios SET activo = ?, version_sesion = version_sesion + 1 WHERE id = ?",
            (int(activo), usuario_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="No se encontró la cuenta.")
        registro = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return _usuario_publico(registro)


def restablecer_contrasena(usuario_id: int, contrasena_temporal: str) -> dict:
    with conexion() as db:
        registro = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        if not registro:
            raise HTTPException(status_code=404, detail="No se encontró la cuenta.")
        if registro["rol"] != "empleado":
            raise HTTPException(
                status_code=403,
                detail="Solo se pueden restablecer contraseñas de empleados.",
            )
        db.execute(
            """
            UPDATE usuarios
            SET hash_contrasena = ?, debe_cambiar_contrasena = 1,
                version_sesion = version_sesion + 1
            WHERE id = ?
            """,
            (_hash_contrasenas.hash(contrasena_temporal), usuario_id),
        )
        actualizado = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
        return _usuario_publico(actualizado)


def guardar_cambio_ubicacion(
    producto_id: int,
    usuario: dict,
    zona_anterior: str,
    estante_anterior: int | None,
    zona_nueva: str,
    estante_nuevo: int | None,
    actualizado_en: str,
) -> None:
    with conexion() as db:
        db.execute(
            """
            INSERT INTO cambios_ubicacion
                (producto_id, usuario_id, nombre_usuario, zona_anterior, estante_anterior,
                 zona_nueva, estante_nuevo, cambiado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                producto_id,
                usuario["id"],
                usuario["nombre"],
                zona_anterior,
                estante_anterior,
                zona_nueva,
                estante_nuevo,
                actualizado_en,
            ),
        )
        db.execute(
            """
            INSERT INTO ubicaciones_guardadas (producto_id, zona, estante, actualizado_en)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(producto_id) DO UPDATE SET
                zona = excluded.zona,
                estante = excluded.estante,
                actualizado_en = excluded.actualizado_en
            """,
            (producto_id, zona_nueva, estante_nuevo, actualizado_en),
        )


def ubicaciones_guardadas() -> dict[int, dict]:
    with conexion() as db:
        registros = db.execute("SELECT * FROM ubicaciones_guardadas").fetchall()
        return {
            registro["producto_id"]: {
                "zona": registro["zona"],
                "estante": registro["estante"],
                "actualizado_en": registro["actualizado_en"],
            }
            for registro in registros
        }


def historial_ubicacion(producto_id: int, limite: int = 20) -> list[dict]:
    with conexion() as db:
        registros = db.execute(
            """
            SELECT id, producto_id, nombre_usuario, zona_anterior, estante_anterior,
                   zona_nueva, estante_nuevo, cambiado_en
            FROM cambios_ubicacion
            WHERE producto_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (producto_id, limite),
        ).fetchall()
        return [dict(registro) for registro in registros]
