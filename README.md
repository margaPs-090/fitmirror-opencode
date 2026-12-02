# FitMirror AI · «Tu talla, en tu mejor versión»

Aplicación web de **FitMirror AI**, empresa tecnológica (cliente ficticio de una asignatura) que desarrolla y comercializa un motor de IA para el **tallaje y la recomendación personalizada de ropa**. La empresa no fabrica ni vende ropa: ofrece a las tiendas online la tecnología para recomendar a cada cliente la talla que mejor le queda a partir de sus medidas corporales.

La aplicación incluye:

- **Web de presentación** con la marca, el eslogan, la propuesta de valor y un **recomendador de tallas**.
- **Perfil de medidas** por usuario (altura, pecho, cintura y cadera), guardado en PostgreSQL.
- **Recomendación por tienda** usando la tabla de tallas de cada marca y el ajuste preferido (ajustado, regular u holgado).
- **Historial de recomendaciones** por usuario.
- **API REST** con un **CRUD completo de tiendas cliente** y endpoints de perfiles y recomendaciones.
- **Base de datos relacional** PostgreSQL con esquema y datos de ejemplo.
- Todo contenedorizado: se levanta con un solo comando.

> **Importante:** el cálculo de medidas por IA es un **mock** (endpoint `POST /api/demo/tallaje`). Estima pecho, cintura y cadera con una fórmula fija a partir de altura y peso. No hay modelo de IA ni procesamiento de imágenes. El recomendador principal no usa ese mock: compara las medidas reales del perfil con las tablas de tallas de cada tienda. La demo se mantiene solo en la API por compatibilidad y ya no aparece en la interfaz.

## Tecnologías y justificación

| Capa | Tecnología | Por qué |
|---|---|---|
| Frontend | HTML + CSS + JavaScript sin framework, servido por **Nginx** | Sin compilación ni `node_modules`: arranca al instante y es fácil de leer. Nginx también reenvía `/api` al backend. |
| Backend | **Python 3.12 + FastAPI** (SQLAlchemy 2, Pydantic) | Muy poco código para una API REST, validación automática y documentación interactiva (Swagger) incluida. |
| Base de datos | **PostgreSQL 16** | Base relacional estándar; el esquema se crea desde `database/init.sql` y el backend siembra las tablas de tallas. |
| Contenedores | **Docker + Docker Compose** | Un Dockerfile por servicio (frontend y backend) y un único `docker-compose.yml`. |

## Estructura

```
fitmirror-ai/
├── docker-compose.yml
├── README.md
├── PROMPTS.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py          # rutas de la API
│       ├── models.py        # modelos SQLAlchemy
│       ├── schemas.py       # esquemas Pydantic
│       ├── database.py      # conexión y sesión
│       ├── recomendador.py  # lógica de recomendación de tallas
│       └── seed.py          # datos de ejemplo idempotentes
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── logo.png             # logotipo de FitMirror AI
│   └── favicon.png
└── database/
    └── init.sql             # esquema + datos de ejemplo
```

## Despliegue local paso a paso

Requisitos: **Docker** y **Docker Compose** (incluido en Docker Desktop).

1. Clona el repositorio y entra en la carpeta:
   ```bash
   git clone <URL-de-tu-repositorio>
   cd fitmirror-ai
   ```
2. Levanta todo:
   ```bash
   docker compose up --build
   ```
   No hace falta crear `.env`: los valores por defecto ya funcionan. Si quieres cambiarlos, copia `.env.example` a `.env` y edítalo.
3. Abre en el navegador:
   - Web: <http://localhost:8080>
   - Documentación interactiva de la API: <http://localhost:8080/api/docs>
   - API directa: <http://localhost:8000/api/salud>
4. Para parar: `Ctrl+C` y después `docker compose down`. Para borrar también los datos: `docker compose down -v`.

Si el puerto 8080 u 8000 están ocupados, cambia `FRONTEND_PORT` o `BACKEND_PORT` en `.env`.

### Nota sobre la base de datos existente

- En una base de datos nueva, PostgreSQL ejecuta `database/init.sql` y crea todas las tablas y datos de ejemplo.
- Si ya existía el volumen antiguo, el backend crea las tablas nuevas al arrancar y siembra las tablas de tallas que falten de forma **idempotente**.
- Si prefieres empezar de cero, ejecuta `docker compose down -v` y después `docker compose up --build`.

## Flujo de uso

1. Entra en **Mi perfil** e introduce tu nombre, email y medidas. El email identifica el perfil en el navegador; no hay contraseña ni autenticación.
2. Ve a **Recomendador**, elige una tienda y el ajuste, o pulsa **Recomendar en todas**.
3. Consulta el resultado: talla recomendada, tienda, ajuste y confianza.
4. Revisa el **Historial** para ver todas tus recomendaciones guardadas.
5. En **Tiendas** puedes mantener el CRUD de tiendas cliente que integran FitMirror AI.

## Modelo de datos

### `tiendas`

Tiendas online cliente de FitMirror AI. Cada tienda actúa como marca y tiene su propia tabla de tallas.

| Campo | Tipo | Notas |
|---|---|---|
| id | serial | clave primaria |
| nombre | varchar(100) | único |
| sitio_web | varchar(200) | |
| sector | varchar(60) | p. ej. «Moda urbana» |
| plan | varchar(20) | `basico`, `pro` o `enterprise` |
| contacto_email | varchar(120) | |
| activa | boolean | aparece o no en el recomendador |
| creado_en | timestamptz | fecha de alta |

### `usuarios`

Usuarios de la demo, identificados por email sin contraseña.

| Campo | Tipo | Notas |
|---|---|---|
| id | serial | clave primaria |
| nombre | varchar(80) | |
| email | varchar(120) | único |
| creado_en | timestamptz | |

### `perfiles`

Medidas actuales del usuario. Un perfil por usuario.

| Campo | Tipo | Notas |
|---|---|---|
| id | serial | clave primaria |
| usuario_id | integer | único, FK a `usuarios` |
| altura_cm | numeric(5,1) | entre 140 y 220 |
| pecho_cm | numeric(5,1) | entre 50 y 200 |
| cintura_cm | numeric(5,1) | entre 40 y 200 |
| cadera_cm | numeric(5,1) | entre 50 y 200 |
| ajuste_preferido | varchar(10) | `ajustado`, `regular` u `holgado` |
| actualizado_en | timestamptz | |

### `tablas_tallas`

Rangos de medidas que corresponden a cada talla de una tienda.

| Campo | Tipo | Notas |
|---|---|---|
| id | serial | clave primaria |
| tienda_id | integer | FK a `tiendas` |
| nombre_talla | varchar(10) | p. ej. `M` |
| orden | integer | orden dentro de la tabla |
| pecho_min / pecho_max | numeric(5,1) | rango de pecho |
| cintura_min / cintura_max | numeric(5,1) | rango de cintura |
| cadera_min / cadera_max | numeric(5,1) | rango de cadera |

### `recomendaciones`

Historial con un snapshot de las medidas usadas.

| Campo | Tipo | Notas |
|---|---|---|
| id | serial | clave primaria |
| usuario_id | integer | FK a `usuarios` |
| tienda_id | integer | FK a `tiendas` |
| tabla_talla_id | integer | FK a `tablas_tallas` |
| talla | varchar(10) | talla recomendada |
| ajuste | varchar(10) | ajuste usado |
| altura_cm / pecho_cm / cintura_cm / cadera_cm | numeric(5,1) | snapshot de medidas |
| confianza | numeric(3,2) | entre 0 y 1 |
| creado_en | timestamptz | |

## API REST

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/salud` | Comprobación de estado |
| GET | `/api/tiendas` | Lista las tiendas |
| GET | `/api/tiendas/{id}` | Detalle de una tienda |
| POST | `/api/tiendas` | Crea una tienda (201) |
| PUT | `/api/tiendas/{id}` | Actualiza una tienda |
| DELETE | `/api/tiendas/{id}` | Elimina una tienda (204) |
| GET | `/api/tiendas/{id}/tallas` | Tabla de tallas de la tienda |
| POST | `/api/usuarios` | Crea o recupera un usuario por email |
| GET | `/api/usuarios/{id}` | Usuario con su perfil |
| GET | `/api/usuarios/{id}/perfil` | Perfil de medidas |
| PUT | `/api/usuarios/{id}/perfil` | Crea o actualiza el perfil |
| POST | `/api/usuarios/{id}/recomendaciones` | Recomienda en una tienda o en todas las activas |
| GET | `/api/usuarios/{id}/recomendaciones` | Historial de recomendaciones |
| DELETE | `/api/usuarios/{id}/recomendaciones/{rec_id}` | Borra una recomendación (204) |
| POST | `/api/demo/tallaje` | **Mock** de tallaje por altura y peso |

Errores habituales: `404` si el recurso no existe, `409` si falta el perfil, la tienda no tiene tabla o el nombre está en uso, y `422` si los datos no son válidos.

Ejemplos:

```bash
# Crear o recuperar usuario
curl -X POST http://localhost:8080/api/usuarios -H "Content-Type: application/json" \
  -d '{"nombre":"Ana","email":"ana@example.com"}'

# Guardar perfil (sustituye 1 por el id del usuario)
curl -X PUT http://localhost:8080/api/usuarios/1/perfil -H "Content-Type: application/json" \
  -d '{"altura_cm":170,"pecho_cm":96,"cintura_cm":80,"cadera_cm":102,"ajuste_preferido":"regular"}'

# Recomendar en una tienda
curl -X POST http://localhost:8080/api/usuarios/1/recomendaciones -H "Content-Type: application/json" \
  -d '{"tienda_id":1,"ajuste":"regular"}'

# Recomendar en todas las tiendas activas
curl -X POST http://localhost:8080/api/usuarios/1/recomendaciones -H "Content-Type: application/json" \
  -d '{"ajuste":"regular"}'
```

## Cómo se calcula la recomendación

1. Se aplica un desplazamiento a las medidas según el ajuste: `ajustado` resta 4 cm, `regular` no cambia y `holgado` suma 4 cm.
2. Para cada talla de la tienda se calcula una distancia ponderada: pecho 50 %, cintura 25 % y cadera 25 %. La distancia es 0 si la medida está dentro del rango y crece si queda fuera.
3. Se elige la talla con menor distancia. En caso de empate se prefiere la talla superior.
4. La confianza se deriva de esa distancia: cuanto mejor encaja, más alta es.

## Decisiones de alcance

- Sin autenticación ni contraseñas: el email identifica al usuario y el navegador guarda su `id` en `localStorage`.
- Los datos de ejemplo (tiendas, tallas y usuarios) son inventados.
- Las contraseñas del `.env.example` son valores de desarrollo, no secretos reales.
- El endpoint de demo sigue disponible, pero la interfaz usa el perfil real de medidas.

## IA utilizadas durante el desarrollo

- **Claude (Anthropic)**: diseño de la arquitectura inicial, generación del backend, frontend, base de datos y Docker, y redacción del README original. Ver [PROMPTS.md](PROMPTS.md).
- **opencode (modelo big-pickle)**: mejora de la interfaz, perfiles de medidas, tablas de tallas por marca, recomendador, historial y actualización de la documentación. Ver [PROMPTS.md](PROMPTS.md).
