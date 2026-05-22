# 💎 StockMaster Pro

**SaaS de gestión de inventario, ventas y facturación** para pequeñas y medianas empresas. Combina un punto de venta ágil, control de inventario con alertas y análisis de rentabilidad estilo Pareto en una sola plataforma.

---

## 🚀 Arquitectura

Micro-servicios desacoplados orquestados con Docker Compose:

| Servicio | Stack | Puerto |
|---|---|---|
| **Backend** | FastAPI · Python 3.10 · SQLAlchemy · SQLite | `8000` |
| **Frontend** | Nuxt 3 · Vue 3 · Pinia · Tailwind CSS · Chart.js | `3000` |
| **PDF** | WeasyPrint | — |
| **Email** | SendGrid API | — |

---

## ✨ Funcionalidades

### 📊 Dashboard inteligente
- Métricas en tiempo real: ventas, utilidad, productos vendidos.
- Alertas de stock bajo (≤ 5 unidades).
- **Análisis de Pareto (80/20)** — identifica automáticamente los productos que generan el 80% de las ganancias.

### 🛒 Punto de Venta (POS)
- Interfaz rápida para registrar ventas.
- Múltiples métodos de pago.
- Carrito con cálculo automático de totales.

### 📦 Gestión de Inventario
- CRUD manual de productos.
- **Importación masiva vía CSV** (`barcode`, `name`, `cost_price`, `sale_price`, `stock`, `category`).
- **Escáner por código de barras** integrado con [Open Food Facts](https://world.openfoodfacts.org/) para autocompletar info de productos.
- Ordenamiento por código, nombre o stock.

### 🧾 Facturación profesional
- Generación de facturas en **PDF** (diseño moderno, WeasyPrint).
- Historial con vista en acordeón para ver detalles sin descargar.
- Re-impresión rápida de facturas previas.
- Las líneas de factura guardan `product_name` históricamente — el cambio futuro de nombre no rompe facturas pasadas.

### 📩 Notificaciones
- **Email** de recuperación de contraseña.
- **Alertas automáticas** cuando un producto baja de 5 unidades.

---

## 🗄️ Esquema de la base de datos

| Modelo | Descripción |
|---|---|
| **User** | Info de la tienda + credenciales hasheadas (bcrypt). |
| **Product** | Catálogo: `barcode`, `name`, `cost_price`, `sale_price`, `stock`, `category`. |
| **Invoice** | Cabecera de venta: fecha, total, método de pago. |
| **InvoiceDetail** | Líneas de factura. Almacena `product_name` históricamente. |

---

## 📂 Estructura

```
stockmaster-vfinal/
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── api/
│   ├── services/
│   └── utils/
└── frontend/
    ├── Dockerfile
    ├── nuxt.config.ts
    ├── package.json
    ├── pages/
    ├── components/
    ├── composables/
    ├── plugins/
    ├── layouts/
    └── assets/
```

---

## 🚀 Setup

### Requisitos
- Docker + Docker Compose

### 1. Variables de entorno

En la raíz del repo (`stockmaster-vfinal/`), crea un `.env` con:

```env
SENDGRID_API_KEY=<tu-api-key>
FROM_EMAIL=<email-verificado-en-sendgrid>
```

El backend tiene su propio `.env` para `SECRET_KEY` y `DATABASE_URL` (ya configurado por defecto a SQLite local).

### 2. Levantar el stack

```bash
docker-compose up --build
```

- Backend: `http://localhost:8000` (docs en `/docs`)
- Frontend: `http://localhost:3000`

Hot-reload activo en ambos servicios (montados como volúmenes).

---

## 📥 Importación masiva (CSV)

Sube un archivo `.csv` con cabeceras exactas:

```csv
barcode,name,cost_price,sale_price,stock,category
7702012345678,Arroz Diana 500g,2000,3500,50,Granos
```

El archivo de ejemplo está en [../data/inventario_inicial.csv](../data/inventario_inicial.csv).

---

## 🔌 Integraciones

- **[Open Food Facts](https://world.openfoodfacts.org/data)** — datos abiertos de productos por código de barras.
- **[SendGrid](https://sendgrid.com/)** — envío transaccional de correos.

---

Desarrollado con enfoque en **velocidad, precisión y diseño premium**. 💎
