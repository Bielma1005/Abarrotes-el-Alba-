# El Alba Abarrotes — Ubicación de productos

Aplicación web para que la encargada de la tienda **El Alba Abarrotes** consulte el precio,
las existencias y **el lugar donde está cada producto**, y lo actualice cuando se cambia de lugar.

- **Frontend:** Angular 21 (componentes standalone y signals)
- **Backend:** Python con FastAPI

---

## Requisitos

| Programa | Versión | Comprobar con |
|---|---|---|
| Python | 3.10 o más reciente | `python --version` |
| Node.js | 20.19 o más reciente | `node --version` |

---

## Cómo ejecutarlo

### Opción fácil (Windows)

Doble clic en estos dos archivos, en este orden. Cada uno abre su propia ventana; no las cierres.

1. `iniciar-backend.bat`
2. `iniciar-frontend.bat` → abre la app en el navegador.

La primera vez tardan unos minutos porque instalan las dependencias. Antes de
arrancar el backend, configura `backend\.env` (ver abajo).

### Opción manual

**Primera vez: configurar al encargado**

Copia `backend\.env.example` como `backend\.env`, genera una clave de firma y
elige el usuario y la contraseña inicial del encargado. La contraseña debe tener
al menos 12 caracteres:

```powershell
Copy-Item backend\.env.example backend\.env
cd backend
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Pega el resultado en `JWT_SECRET_KEY` y configura `ADMIN_USERNAME` y
`ADMIN_PASSWORD` en `backend\.env`. Ese usuario se crea una sola vez al inicializar
la base de datos; el encargado deberá cambiar su contraseña al entrar por primera vez.
Después de confirmar que el primer inicio de sesión funciona, elimina
`ADMIN_PASSWORD` de `backend\.env`; ya no se necesita y el hash queda en SQLite.
**No compartas ni subas `backend\.env` a GitHub.**

Cada persona que clone el proyecto debe crear su propio `backend\.env`; su primer
usuario y contraseña serán solo para su instalación local. Git no comparte cuentas
ni contraseñas: para probar el inicio de sesión, cada colaboradora configura sus
propias credenciales en ese archivo.

**Terminal 1 — backend**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows (en Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0
```

**Terminal 2 — frontend**

```bash
cd frontend
npm install
ng serve --host 0.0.0.0
```

Abrir **http://localhost:4200**

### Descargar fotos de ferretería

Las fotos locales no se guardan en Git. Después de instalar las dependencias del
backend, cada colaboradora puede descargarlas desde Truper con:

```powershell
cd backend
python scripts\descargar_imagenes_truper.py
```

El script omite las fotos que ya existen y genera `backend\reporte_imagenes_truper.csv`.

### Acceso desde los teléfonos del equipo

La computadora y los teléfonos deben estar conectados a la misma red Wi-Fi.
El frontend ya se inicia escuchando en la red local y usa la dirección de la
computadora para conectarse al backend. Agrega el origen de esa computadora a
`FRONTEND_ORIGINS` en `backend\.env` (por ejemplo,
`http://192.168.1.25:4200`) y reinicia el backend. En cada teléfono abre
`http://192.168.1.25:4200`, sustituyendo la IP por la de la computadora. Puede
ser necesario permitir los puertos 4200 y 8000 en el firewall de Windows.

Esta configuración es para una red local de confianza. Para publicar la app en
Internet se necesita alojar el backend y frontend con HTTPS, configurar el URL de
la API en `frontend/src/environments/environment.ts` y permitir el origen del
frontend en `FRONTEND_ORIGINS`; no expongas directamente el servidor de desarrollo.

La documentación interactiva de la API está en **http://127.0.0.1:8000/docs**

---

## Qué hace la app

| Página | Para qué sirve |
|---|---|
| **Inicio** | Buscar productos y consultar los últimos cambios de ubicación. |
| **Productos** | Lista completa con buscador, filtro por sección (Abarrotes, Ferretería, Ropa, Mezcal, Típicos del Istmo), por categoría, sin ubicación y por agotarse. Registrar productos nuevos. |
| **Ubicaciones** | Explorar un mapa esquemático y ver qué productos hay en cada zona. |
| **Personal** | Solo el encargado puede crear y desactivar cuentas de empleados. |

Al tocar cualquier producto se abre una ventana con su foto, precio y piezas, dónde está
y cuándo se actualizó. Desde ahí se **cambia de lugar** (eligiendo una zona y, si se quiere,
el número de estante), se le **toma o cambia la foto** y se consulta quién cambió antes
su ubicación.

### Cuentas y permisos

- Cada persona entra con su propia cuenta desde su teléfono.
- El encargado crea las cuentas y asigna una contraseña temporal de al menos 12 caracteres.
- La persona debe cambiar esa contraseña en su primer acceso.
- Solo el encargado puede administrar cuentas; cada movimiento de ubicación queda
  guardado con la persona, fecha, producto y ubicación anterior/nueva.
- Las contraseñas se guardan con hash Argon2. Las sesiones vencen después de 12 horas;
  desactivar una cuenta invalida sus sesiones activas.
- Usuarios, historial y ubicaciones modificadas se guardan en
  `backend\data\el_alba.sqlite3`, excluida de Git. Haz respaldos de esa base de datos.
- No hay recuperación automática de contraseña: el encargado debe asignar una nueva
  contraseña temporal al empleado.

### Pruebas del backend

```powershell
cd backend
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\venv\Scripts\python.exe -m pytest
```

---

## Estructura

```
abarrotes-el-alba/
├── backend/
│   ├── app/
│   │   ├── controllers/   Conectan las rutas con los servicios
│   │   ├── core/          Configuración (CORS, carpeta de fotos)
│   │   ├── data/          Productos y zonas de la tienda
│   │   ├── models/        Estructura de los datos (Pydantic)
│   │   ├── routes/        Endpoints de la API
│   │   ├── services/      Lógica: búsqueda, cambio de ubicación, fotos
│   │   └── main.py        Arranque de FastAPI
│   └── requirements.txt
│
└── frontend/
    ├── public/
    │   ├── categorias/    Dibujos que se usan cuando un producto no tiene foto
    │   └── secciones/     Fotos de las secciones de la tienda (ver LEEME.txt)
    └── src/app/
        ├── core/          Servicio de avisos
        ├── layout/        Menú lateral
        ├── shared/        Buscador, avisos y utilidades reutilizables
        └── features/
            ├── inicio/
            ├── productos/ Modelo, servicio, lista, ventana de producto, formulario
            └── ubicaciones/
```

---

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/productos/` | Lista de productos (filtros opcionales: `seccion`, `categoria`, `buscar`) |
| GET | `/productos/{id}` | Un producto |
| POST | `/productos/` | Registrar un producto |
| PUT | `/productos/{id}/ubicacion` | Cambiar de lugar un producto |
| POST | `/productos/{id}/imagen` | Subir la foto de un producto |
| DELETE | `/productos/{id}/imagen` | Quitar la foto |
| GET | `/productos/zonas` | Zonas de la tienda |
| GET | `/productos/categorias` | Categorías existentes |
| POST | `/auth/login` | Iniciar sesión |
| GET | `/auth/me` | Consultar la cuenta actual |
| POST | `/auth/cambiar-contrasena` | Cambiar una contraseña temporal o actual |
| GET/POST | `/auth/usuarios` | Listar cuentas o crear un empleado (encargado) |
| PATCH | `/auth/usuarios/{id}` | Activar o desactivar una cuenta (encargado) |
| POST | `/auth/usuarios/{id}/contrasena` | Asignar una nueva contraseña temporal (encargado) |
| GET | `/auth/historial/{producto_id}` | Consultar los cambios de ubicación de un producto |

Todas las rutas `/productos` y las rutas de historial/cuentas requieren un token
de sesión. La única excepción pública de autenticación es `POST /auth/login`.

---

## Para ajustar

- **Zonas de la tienda:** `backend/app/data/zonas_data.py`
- **Productos:** `backend/app/data/productos_data.py`
- **Colores:** `frontend/src/styles.scss`
- **Fotos de secciones:** `frontend/public/secciones/` (`abarrotes.jpg`, `ferreteria.jpg`, `ropa.jpg`, `mezcal.jpg`, `tipicos.jpg`)

## Limitaciones conocidas

- Los productos y sus ubicaciones se guardan **en memoria**: si se reinicia el backend,
  vuelven a los datos iniciales, excepto las ubicaciones modificadas, que se guardan en
  SQLite junto con su historial. Los productos nuevos y las existencias actualizadas
  todavía no persisten. Las fotos sí se conservan (se guardan como archivos).
- Por ahora solo está cargada la lista de **abarrotes** (112 productos).
