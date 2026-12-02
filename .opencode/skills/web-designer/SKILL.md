---
name: web-designer
description: Buenas prácticas de diseño web con HTML5 semántico, CSS responsive y accesibilidad. Úsala cada vez que se cree o modifique código de una página o componente web.
---
# Diseñador web semántico

Usa esta skill cada vez que el usuario pida crear o modificar el HTML, el CSS o el JavaScript de una página web.

## Reglas obligatorias
- **HTML semántico:** usa `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>`. No abuses de los `<div>`.
- **CSS moderno:** diseña con Flexbox o CSS Grid. Usa unidades relativas (`rem`, `%`, `clamp()`) en lugar de píxeles fijos.
- **Responsive:** enfoque móvil primero, con media queries para tableta y escritorio. Evita desbordamientos horizontales y elementos solapados.
- **Accesibilidad:** atributo `alt` en todas las imágenes, orden lógico de encabezados (`<h1>`, `<h2>`...), etiquetas `<label>` asociadas a cada campo de formulario, contraste suficiente y foco visible al navegar con teclado.
- **Formularios:** validación clara, mensajes de error junto al campo y tipos de input adecuados (`type="number"` para las medidas).
- **Organización:** estilos en un archivo CSS con variables en `:root`, sin estilos en línea. JavaScript separado del HTML.
- **Respeta lo existente:** no rompas la estructura ni las rutas actuales de la aplicación sin necesidad.

## Formato de respuesta
Al final de tu respuesta incluye una sección breve llamada **"Validación de Skill"** que indique, punto por punto, cómo el código entregado cumple estas reglas.