---
name: api-fastapi
description: Reglas para modificar el backend FastAPI de FitMirror AI. Úsala siempre que se toque backend/.
---
# Backend FastAPI de FitMirror AI

Usa esta skill cada vez que el usuario pida crear, modificar o revisar código del backend (`backend/`), endpoints, modelos, esquemas o datos de ejemplo.

## Fuente de verdad y sincronización

- El esquema está definido **dos veces**: `database/init.sql` y `backend/app/models.py`. Cualquier cambio de columnas, tipos, `NOT NULL`, `UNIQUE`, `CHECK`, claves foráneas u `ON DELETE` debe aplicarse en **ambos**.
- La API se define con Pydantic en `backend/app/schemas.py`: si cambias un modelo, actualiza también el esquema y el `response_model` del endpoint.
- Los datos de ejemplo están duplicados: tiendas y tallas en `database/init.sql`, y tallas en `backend/app/seed.py` (`TABLAS_POR_TIENDA`). Actualiza los dos o el volumen nuevo y el existente divergirán.
- `init.sql` solo se ejecuta al crear un volumen vacío. `create_all()` en el arranque únicamente crea tablas que faltan: **no altera columnas existentes**. Para cambios en tablas ya creadas, edita `init.sql` y reinicia con `docker compose down -v` (o migra manualmente).

## Idioma y tono

- Todos los mensajes de error (`HTTPException`), docstrings, comentarios y textos de la API van en **español**, igual que los campos de la API y las columnas de la base de datos.
- Mensajes breves, claros y orientados al usuario final; nada de trazas técnicas ni nombres internos.

## Códigos de error y respuesta

- **404** cuando el recurso no existe (`tienda`, `usuario` o `recomendación`). Usa los helpers existentes `_obtener`, `_obtener_usuario`, etc.
- **409** para conflictos de negocio:
  - el usuario no tiene perfil de medidas,
  - la tienda no tiene tabla de tallas,
  - no hay tiendas activas o ninguna con tallas,
  - ya existe una tienda con ese nombre.
- **422** lo genera automáticamente FastAPI/Pydantic con las restricciones de `schemas.py` (rangos de medidas, longitudes, `Literal` de plan y ajuste, patrón de email). No dupliques esas validaciones a mano ni devuelvas 400.
- Usa **201** en `POST` que crean recursos y **204** con `Response(status_code=204)` en los `DELETE`.
- Todo endpoint que devuelva datos debe declarar `response_model`.

## Verificación

- El backend se copia dentro de la imagen y uvicorn arranca sin `--reload`: tras editar `backend/`, ejecuta `docker compose up --build`.
- Comprueba los cambios con Swagger en <http://localhost:8080/api/docs> o con `curl http://localhost:8080/api/...`.
- No modifiques ni muestres `.env`; la plantilla versionada es `.env.example`.
