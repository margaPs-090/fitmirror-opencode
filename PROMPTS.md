# Prompts utilizados

Registro de los prompts empleados para generar el proyecto y resumen de lo que produjo cada uno.

## Prompt 1 · Generación completa del proyecto

**IA:** Claude (Anthropic)

**Prompt (resumen fiel):**
Se pidió actuar como equipo de ingeniería full-stack para diseñar y construir una aplicación web para el cliente ficticio **FitMirror AI** (motor de IA para tallaje y recomendación de ropa a partir de fotos del móvil; eslogan «Tu talla, en tu mejor versión»). Prioridad: stack sencillo y que todo funcione con `docker compose up`, sin autenticación ni pruebas extensas. Requisitos: frontend de presentación de marca, backend con API REST, base de datos con esquema, CRUD completo de una entidad coherente con el negocio, un Dockerfile por servicio y `docker-compose.yml`, `README.md` (descripción, tecnologías, despliegue paso a paso, IA utilizadas), archivo Markdown con los prompts, `.env.example`, carpetas separadas, textos en español, y mock documentado del cálculo de medidas.

**Qué generó:**
- Decisión de stack: Nginx + HTML/CSS/JS (frontend), FastAPI (backend), PostgreSQL (base de datos).
- `docker-compose.yml` con healthcheck de la base de datos y valores por defecto (no requiere `.env`) y `.env.example`.
- `database/init.sql`: tabla `tiendas` y 4 filas de ejemplo.
- Backend: CRUD de `tiendas`, endpoint mock `POST /api/demo/tallaje`, validaciones y errores 404/409/422.
- Frontend: página de marca con demo de tallaje, secciones de funcionamiento y propuesta de valor, y gestión CRUD de tiendas.
- `README.md` y este archivo.

## Prompt 2 · Mejora de interfaz, perfiles y recomendaciones

**IA:** opencode (modelo big-pickle)

**Prompt (resumen fiel):**
Se pidió leer `prompt-mejora.md` y convertir FitMirror AI en una aplicación más completa: rediseñar la interfaz con paleta morada y azul oscuro sobre fondo claro usando el logo existente, añadir un perfil de medidas (altura, pecho, cintura y cadera) guardado en la base de datos, recomendar una talla por tienda con tablas de tallas por marca y ajuste (ajustado, regular u holgado), mostrar un historial de recomendaciones por usuario y mantener el CRUD de tiendas y `docker compose up`. Antes de implementar había que analizar el código, proponer un plan por fases y esperar confirmación. No se debía modificar ni mostrar `.env`, y todos los textos de la web debían estar en español.

**Qué generó:**
- Rediseño completo del frontend con un sistema de diseño morado/azul noche, logo, navegación responsive, perfil, recomendador, historial y CRUD de tiendas.
- Tablas nuevas `usuarios`, `perfiles`, `tablas_tallas` y `recomendaciones`, con seeds de tallas por marca.
- Endpoints de usuarios, perfiles, tablas de tallas, recomendaciones e historial, manteniendo el CRUD de tiendas y el mock de tallaje.
- Motor de recomendación (`recomendador.py`) con desplazamiento por ajuste, distancia ponderada y confianza.
- Seed idempotente al arrancar para no obligar a borrar el volumen existente.
- Actualización de `README.md`, `PROMPTS.md` y creación de `.env.example`.
