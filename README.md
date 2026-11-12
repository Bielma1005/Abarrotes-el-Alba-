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

La primera vez tardan unos minutos porque instalan las dependencias.

### Opción manual

**Terminal 1 — backend**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows (en Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Terminal 2 — frontend**

```bash
cd frontend
npm install
ng serve
```

Abrir **http://localhost:4200**

La documentación interactiva de la API está en **http://127.0.0.1:8000/docs**

---

## Qué hace la app

| Página | Para qué sirve |
|---|---|
| **Inicio** | Buscar un producto, ver cuántos hay sin ubicación o por agotarse, y los últimos que se movieron. |
| **Productos** | Lista completa con buscador, filtro por sección (Abarrotes, Ferretería, Ropa, Mezcal, Típicos del Istmo), por categoría, sin ubicación y por agotarse. Registrar productos nuevos. |
| **Ubicaciones** | Ver qué productos hay en cada zona de la tienda. |

Al tocar cualquier producto se abre una ventana con su foto, precio y piezas, dónde está
y cuándo se actualizó. Desde ahí se **cambia de lugar** (eligiendo una zona y, si se quiere,
el número de estante) y se le **toma o cambia la foto**.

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

---

## Para ajustar

- **Zonas de la tienda:** `backend/app/data/zonas_data.py`
- **Productos:** `backend/app/data/productos_data.py`
- **Colores:** `frontend/src/styles.scss`
- **Fotos de secciones:** `frontend/public/secciones/` (`abarrotes.jpg`, `ferreteria.jpg`, `ropa.jpg`, `mezcal.jpg`, `tipicos.jpg`)

## Limitaciones conocidas

- Los productos y sus ubicaciones se guardan **en memoria**: si se reinicia el backend,
  vuelven a los datos iniciales. Las fotos sí se conservan (se guardan como archivos).
- Por ahora solo está cargada la lista de **abarrotes** (112 productos).
