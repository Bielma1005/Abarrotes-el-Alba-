from copy import deepcopy

from fastapi.testclient import TestClient

from app.data.productos_data import productos_db
from app.main import app
from app.services import auth_service, productos_service

ADMIN_USER = "encargado-prueba"
ADMIN_PASSWORD = "clave-inicial-de-prueba-123"
ADMIN_NEW_PASSWORD = "clave-nueva-del-encargado-123"
EMPLOYEE_PASSWORD = "clave-temporal-empleado-123"
EMPLOYEE_NEW_PASSWORD = "clave-personal-empleado-123"


def iniciar(client: TestClient, usuario: str, contrasena: str) -> dict:
    respuesta = client.post(
        "/auth/login",
        json={"usuario": usuario, "contrasena": contrasena},
    )
    assert respuesta.status_code == 200
    return respuesta.json()


def autorizacion(sesion: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {sesion['access_token']}"}


def actualizar_clave(client: TestClient, sesion: dict, actual: str, nueva: str) -> dict:
    respuesta = client.post(
        "/auth/cambiar-contrasena",
        headers=autorizacion(sesion),
        json={"contrasena_actual": actual, "contrasena_nueva": nueva},
    )
    assert respuesta.status_code == 200
    return respuesta.json()


def entrar_como_encargado(client: TestClient) -> dict:
    sesion = iniciar(client, ADMIN_USER, ADMIN_PASSWORD)
    return actualizar_clave(client, sesion, ADMIN_PASSWORD, ADMIN_NEW_PASSWORD)


def test_requires_authentication_and_forces_initial_password_change(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_service, "RUTA_BASE_DATOS", tmp_path / "auth.sqlite3")
    monkeypatch.setattr(auth_service, "CLAVE_JWT", "test-signing-key-with-at-least-32-characters")
    monkeypatch.setattr(auth_service, "USUARIO_ADMIN_INICIAL", ADMIN_USER)
    monkeypatch.setattr(auth_service, "CONTRASENA_ADMIN_INICIAL", ADMIN_PASSWORD)

    original_productos = deepcopy(productos_db)
    productos_db[:] = deepcopy(original_productos)
    try:
        with TestClient(app) as client:
            assert client.get("/productos/").status_code == 401

            sesion = iniciar(client, ADMIN_USER, ADMIN_PASSWORD)
            assert sesion["usuario"]["debe_cambiar_contrasena"] is True
            assert client.get("/auth/usuarios", headers=autorizacion(sesion)).status_code == 403
            assert client.get("/productos/", headers=autorizacion(sesion)).status_code == 403

            sesion = actualizar_clave(client, sesion, ADMIN_PASSWORD, ADMIN_NEW_PASSWORD)
            assert sesion["usuario"]["debe_cambiar_contrasena"] is False
            assert client.get("/productos/", headers=autorizacion(sesion)).status_code == 200
    finally:
        productos_db[:] = original_productos


def test_only_manager_can_create_and_manage_employee_accounts(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_service, "RUTA_BASE_DATOS", tmp_path / "auth.sqlite3")
    monkeypatch.setattr(auth_service, "CLAVE_JWT", "test-signing-key-with-at-least-32-characters")
    monkeypatch.setattr(auth_service, "USUARIO_ADMIN_INICIAL", ADMIN_USER)
    monkeypatch.setattr(auth_service, "CONTRASENA_ADMIN_INICIAL", ADMIN_PASSWORD)

    with TestClient(app) as client:
        encargado = entrar_como_encargado(client)
        invalido = client.post(
            "/auth/usuarios",
            headers=autorizacion(encargado),
            json={
                "usuario": 123,
                "nombre": "Persona inválida",
                "contrasena_temporal": EMPLOYEE_PASSWORD,
            },
        )
        assert invalido.status_code == 422

        creado = client.post(
            "/auth/usuarios",
            headers=autorizacion(encargado),
            json={
                "usuario": "empleada.ana",
                "nombre": "Ana López",
                "contrasena_temporal": EMPLOYEE_PASSWORD,
            },
        )
        assert creado.status_code == 201
        assert creado.json()["debe_cambiar_contrasena"] is True

        empleado = iniciar(client, "empleada.ana", EMPLOYEE_PASSWORD)
        assert client.get("/auth/usuarios", headers=autorizacion(empleado)).status_code == 403
        empleado = actualizar_clave(
            client,
            empleado,
            EMPLOYEE_PASSWORD,
            EMPLOYEE_NEW_PASSWORD,
        )
        assert client.post(
            "/auth/usuarios",
            headers=autorizacion(empleado),
            json={
                "usuario": "otro-empleado",
                "nombre": "Otra persona",
                "contrasena_temporal": EMPLOYEE_PASSWORD,
            },
        ).status_code == 403

        reiniciada = client.post(
            f"/auth/usuarios/{creado.json()['id']}/contrasena",
            headers=autorizacion(encargado),
            json={"contrasena_temporal": "nueva-temporal-para-ana"},
        )
        assert reiniciada.status_code == 200
        assert reiniciada.json()["debe_cambiar_contrasena"] is True
        assert client.get("/productos/", headers=autorizacion(empleado)).status_code == 401


def test_location_history_records_actor_and_persists_last_location(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_service, "RUTA_BASE_DATOS", tmp_path / "auth.sqlite3")
    monkeypatch.setattr(auth_service, "CLAVE_JWT", "test-signing-key-with-at-least-32-characters")
    monkeypatch.setattr(auth_service, "USUARIO_ADMIN_INICIAL", ADMIN_USER)
    monkeypatch.setattr(auth_service, "CONTRASENA_ADMIN_INICIAL", ADMIN_PASSWORD)

    original_productos = deepcopy(productos_db)
    productos_db[:] = deepcopy(original_productos)
    try:
        with TestClient(app) as client:
            encargado = entrar_como_encargado(client)
            creado = client.post(
                "/auth/usuarios",
                headers=autorizacion(encargado),
                json={
                    "usuario": "empleada.ana",
                    "nombre": "Ana López",
                    "contrasena_temporal": EMPLOYEE_PASSWORD,
                },
            ).json()
            empleado = iniciar(client, "empleada.ana", EMPLOYEE_PASSWORD)
            empleado = actualizar_clave(client, empleado, EMPLOYEE_PASSWORD, EMPLOYEE_NEW_PASSWORD)

            movido = client.put(
                "/productos/1/ubicacion",
                headers=autorizacion(empleado),
                json={"zona": "Entrada", "estante": 2},
            )
            assert movido.status_code == 200
            historial = client.get(
                "/auth/historial/1",
                headers=autorizacion(encargado),
            )
            assert historial.status_code == 200
            assert historial.json()[0]["nombre_usuario"] == "Ana López"
            assert historial.json()[0]["zona_anterior"] == "Sin asignar"
            assert historial.json()[0]["zona_nueva"] == "Entrada"

            productos_service.aplicar_ubicaciones_guardadas()
            assert client.get("/productos/1", headers=autorizacion(empleado)).json()["ubicacion"] == {
                "zona": "Entrada",
                "estante": 2,
            }

            desactivado = client.patch(
                f"/auth/usuarios/{creado['id']}",
                headers=autorizacion(encargado),
                json={"activo": False},
            )
            assert desactivado.status_code == 200
            assert client.get("/productos/", headers=autorizacion(empleado)).status_code == 401
    finally:
        productos_db[:] = original_productos
