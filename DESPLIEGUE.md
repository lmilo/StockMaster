# Despliegue

Mismo patrón que `gestion-glosas`: **Render** (Docker, plan gratuito) y **Neon** (Postgres gratuito; el de Render expira a los 30 días).

| Pieza | Servicio |
|---|---|
| API (`backend/`) | Render, servicio Docker `stockmaster-api` |
| Web (`frontend/`) | Render, servicio Docker `stockmaster-web` |
| Base de datos | Neon |
| Correo (opcional) | SendGrid; sin clave los avisos solo se escriben en el log |

> **Render gratuito duerme.** Tras 15 minutos sin tráfico, la siguiente petición tarda cerca de 50 s. Avísalo al compartir el enlace.

## 1. Neon

1. Crea un proyecto en [neon.tech](https://neon.tech), en una región cercana a Render.
2. Copia la cadena de conexión; debe terminar en `?sslmode=require`.
3. No hay migraciones que correr: la API crea las tablas al arrancar.

## 2. Render

1. **New → Blueprint** y apunta al repo; Render lee `render.yaml`.
2. En `stockmaster-api` define:
   - `DATABASE_URL`: la cadena de Neon.
   - `CORS_ORIGINS`: la URL pública de `stockmaster-web` (por ejemplo `https://stockmaster-web.onrender.com`).
   - `SECRET_KEY` se genera sola; `COOKIE_SECURE=true` ya viene puesto.
3. En `stockmaster-web` define `NUXT_BACKEND_URL` con la URL pública de la API. **Se fija al compilar**, así que si la cambias hay que volver a desplegar la web.
4. Comprueba `https://<api>.onrender.com/` (debe responder `{"message": ...}`) y luego entra a la web.

## Notas

- Con SQLite el disco de Render es efímero: sin `DATABASE_URL` los datos se pierden en cada despliegue.
- Sin `SECRET_KEY` fija, cada reinicio cierra todas las sesiones.
