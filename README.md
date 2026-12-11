# StockMaster

Inventario, punto de venta y facturación para una tienda pequeña. Escaneas o buscas un producto, cobras, y el stock baja solo; el panel te muestra qué productos generan la mayor parte de tu utilidad (análisis de Pareto 80/20) y te avisa cuando algo se está acabando.

![Panel de control](docs/img/dashboard.png)

<img src="docs/img/inventario-movil.png" alt="Inventario en móvil" width="260">

## Qué hace

- **Inventario:** crear, editar y borrar productos; importar un CSV; buscar y ordenar; autocompletar por código de barras con Open Food Facts.
- **Ventas:** caja con escáner (cámara o lector) o búsqueda por nombre; factura en PDF.
- **Stock seguro:** la venta descuenta el stock en una sola operación atómica. Dos cajas vendiendo lo último a la vez no dejan el stock en negativo, y si una línea falla no se guarda nada.
- **Alertas:** correo cuando un producto queda con 5 unidades o menos (SendGrid; sin clave solo escribe en el log).
- **Reportes:** ventas totales, utilidad neta y Pareto de utilidad por producto.
- **Multitienda:** cada cuenta ve únicamente sus propios datos.

## Arquitectura

| Capa | Tecnología |
|---|---|
| API | FastAPI · SQLAlchemy · SQLite (local) o PostgreSQL (Neon) · JWT en cookie `httpOnly` |
| Web | Nuxt 3 · Vue 3 · Pinia · Tailwind · Chart.js |
| PDF y correo | WeasyPrint · SendGrid |

El navegador solo habla con Nuxt; Nuxt reenvía `/api/**` al backend, así la cookie de sesión es del mismo origen.

```
backend/    API FastAPI (api/, services/, utils/, tests/)
frontend/   Nuxt 3
data/       inventario_inicial.csv (49 productos de ejemplo, ficticios)
render.yaml Blueprint de despliegue
```

## Cómo correrlo

Con Docker (puertos 8130 para la API y 3233 para la web):

```bash
cp .env.example .env        # y cambia SECRET_KEY
docker compose up --build
```

Sin Docker:

```bash
# API
cd backend && python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
SECRET_KEY=dev CORS_ORIGINS=http://localhost:3233 uvicorn main:app --port 8130

# Web (otra terminal)
cd frontend && npm install
NUXT_BACKEND_URL=http://localhost:8130 npm run build
NUXT_BACKEND_URL=http://localhost:8130 PORT=3233 node .output/server/index.mjs
```

Abre http://localhost:3233, crea una cuenta e importa `data/inventario_inicial.csv` desde Inventario.

| Variable | Para qué |
|---|---|
| `SECRET_KEY` | Firma de las sesiones. Sin ella se genera una aleatoria por proceso (las sesiones mueren al reiniciar). |
| `DATABASE_URL` | SQLAlchemy URL. Por defecto SQLite local; en producción, Postgres. |
| `CORS_ORIGINS` | Orígenes permitidos, separados por coma. |
| `COOKIE_SECURE` | `true` detrás de HTTPS. |
| `NUXT_BACKEND_URL` | A dónde reenvía Nuxt `/api/**`. Se fija al compilar. |
| `SENDGRID_API_KEY`, `FROM_EMAIL` | Opcionales; sin ellas los correos se simulan. |

## Pruebas

```bash
cd backend && pytest -q    # 14 pruebas: auth, CRUD, ventas, stock atómico, concurrencia, CSV, PDF
ruff check .
```

La integración continua (GitHub Actions) corre ruff, pytest y el build de Nuxt.

## Despliegue

Render (gratis) + Neon: ver [DESPLIEGUE.md](DESPLIEGUE.md). En el plan gratuito de Render el servicio se duerme y la primera petición tarda cerca de 50 s.

## Estado

Funciona de punta a punta en local: registro, inicio de sesión, importación, ventas con PDF, panel y vista móvil. Pendiente, de forma honesta:

- No hay pruebas automáticas del frontend (el recorrido se verificó a mano con Playwright).
- Cada cuenta es una tienda; no hay roles ni varios usuarios por tienda.
- El Pareto «Top 20 %» queda vacío con muy pocas ventas.
- La edición de perfil se abre con doble clic, que no existe en pantallas táctiles.

<details>
<summary>English summary</summary>

**StockMaster** is a small-shop inventory, point-of-sale and invoicing app. FastAPI + SQLAlchemy backend (SQLite locally, PostgreSQL in production) and a Nuxt 3 frontend.

- Product CRUD, CSV import, barcode lookup (Open Food Facts), PDF invoices, low-stock email alerts, Pareto (80/20) profit report.
- Sales decrement stock in a single atomic conditional `UPDATE`, so concurrent sales never oversell and a failed line rolls back the whole invoice.
- Per-store data isolation, JWT session in an `httpOnly` cookie.
- Run it: `cp .env.example .env && docker compose up --build` → API on `:8130`, web on `:3233`. Tests: `cd backend && pytest -q` (14 tests). CI runs ruff, pytest and the Nuxt build.
- Deploy: Render free tier + Neon, see `DESPLIEGUE.md` (free tier sleeps, first request ~50 s).
- Known gaps: no frontend tests, single user per store.

</details>

## Licencia

MIT
