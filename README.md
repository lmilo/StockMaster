# Saas

Workspace de proyectos SaaS.

## 📁 Contenido

| Ruta | Descripción |
|---|---|
| [stockmaster-vfinal/](stockmaster-vfinal/) | **StockMaster Pro** — SaaS de inventario, ventas y facturación (FastAPI + Nuxt 3 + Docker). Ver [su README](stockmaster-vfinal/README.md). |
| [data/inventario_inicial.csv](data/inventario_inicial.csv) | Dataset de ejemplo para la importación masiva de productos en StockMaster. |

## 🚀 Inicio rápido

```bash
cd stockmaster-vfinal
docker-compose up --build
```

- Backend (FastAPI): `http://localhost:8000` — docs en `/docs`
- Frontend (Nuxt): `http://localhost:3000`

Detalle completo de arquitectura, esquema de DB y configuración en [stockmaster-vfinal/README.md](stockmaster-vfinal/README.md).
