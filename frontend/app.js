const $ = (selector, contexto = document) => contexto.querySelector(selector);
const $$ = (selector, contexto = document) => [...contexto.querySelectorAll(selector)];
const esc = (valor) =>
  String(valor ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const CLAVE_USUARIO = "fitmirror_usuario_id";
const PLANES = { basico: "Básico", pro: "Pro", enterprise: "Enterprise" };
const AJUSTES = { ajustado: "Ajustado", regular: "Regular", holgado: "Holgado" };

const estado = {
  usuario: null,
  perfil: null,
  tiendas: [],
  recomendaciones: [],
};

const num = new Intl.NumberFormat("es-ES", { maximumFractionDigits: 1 });
const fecha = new Intl.DateTimeFormat("es-ES", { dateStyle: "medium", timeStyle: "short" });

async function api(ruta, opciones = {}) {
  let resp;
  try {
    resp = await fetch("/api" + ruta, {
      headers: { "Content-Type": "application/json" },
      ...opciones,
    });
  } catch {
    throw new Error("No se pudo conectar con el servidor. Comprueba tu conexión e inténtalo de nuevo.");
  }
  if (resp.status === 204) return null;
  const datos = await resp.json().catch(() => null);
  if (!resp.ok) {
    if (resp.status === 422) {
      throw new Error("Revisa los datos introducidos: hay valores fuera de rango o incompletos.");
    }
    const detalle = datos && datos.detail;
    const texto = Array.isArray(detalle) ? detalle.map((e) => e.msg).join(". ") : detalle;
    throw new Error(texto || "Ha ocurrido un error inesperado.");
  }
  return datos;
}

function fijarMensaje(selector, texto = "", tipo = "") {
  const el = $(selector);
  if (!el) return;
  el.textContent = texto;
  el.className = "mensaje" + (tipo ? " " + tipo : "");
}

const formatearMedida = (valor) => num.format(Number(valor));
const formatearFecha = (valor) => fecha.format(new Date(valor));

/* ------------------------------ Navegación ------------------------------ */
const nav = $("#nav-principal");
const menuBtn = $("#menu-btn");

function cerrarMenu() {
  nav.classList.remove("nav--abierta");
  menuBtn.setAttribute("aria-expanded", "false");
}

function mostrarPestana(nombre, { desplazar = true } = {}) {
  const existe = Boolean($(`.pestana[data-pestana="${nombre}"]`));
  const objetivo = existe ? nombre : "inicio";
  $$(".pestana").forEach((seccion) => {
    seccion.hidden = seccion.dataset.pestana !== objetivo;
  });
  $$(".nav__enlace").forEach((enlace) => {
    enlace.classList.toggle("activo", enlace.dataset.pestana === objetivo);
  });
  cerrarMenu();
  if (window.location.hash !== "#" + objetivo) {
    history.replaceState(null, "", "#" + objetivo);
  }
  if (desplazar) window.scrollTo({ top: 0, behavior: "smooth" });
  if (objetivo === "historial") cargarHistorial();
  if (objetivo === "recomendador") actualizarAvisoPerfil();
}

function iniciarNavegacion() {
  $$("a[data-pestana], button[data-pestana]").forEach((el) => {
    el.addEventListener("click", (evento) => {
      evento.preventDefault();
      mostrarPestana(el.dataset.pestana);
    });
  });
  menuBtn.addEventListener("click", () => {
    const abierto = nav.classList.toggle("nav--abierta");
    menuBtn.setAttribute("aria-expanded", String(abierto));
  });
  const inicial = window.location.hash.replace("#", "") || "inicio";
  mostrarPestana(inicial, { desplazar: false });
  window.addEventListener("hashchange", () => {
    mostrarPestana(window.location.hash.replace("#", "") || "inicio", { desplazar: false });
  });
}

/* ------------------------------ Usuario y perfil ------------------------------ */
function actualizarChipUsuario() {
  const chip = $("#usuario-chip");
  const nombre = $("#usuario-nombre");
  if (estado.usuario) {
    chip.hidden = false;
    nombre.textContent = estado.usuario.nombre;
    chip.title = estado.usuario.email;
  } else {
    chip.hidden = true;
    nombre.textContent = "";
    chip.title = "";
  }
}

function actualizarAvisoPerfil() {
  const tienePerfil = Boolean(estado.usuario && estado.perfil);
  const hayTiendas = estado.tiendas.some((t) => t.activa);
  const aviso = $("#aviso-perfil");
  if (aviso) aviso.hidden = tienePerfil;
  const boton = $("#btn-recomendar");
  const botonTodas = $("#btn-todas");
  if (boton) boton.disabled = !tienePerfil || !hayTiendas;
  if (botonTodas) botonTodas.disabled = !tienePerfil || !hayTiendas;
}

function actualizarEstadoPerfil() {
  const tiene = Boolean(estado.usuario && estado.perfil);
  const badge = $("#estado-perfil");
  if (badge) {
    badge.textContent = tiene ? "Perfil guardado" : "Sin perfil guardado";
    badge.className = "estado-perfil " + (tiene ? "ok" : "off");
  }
  actualizarAvisoPerfil();
}

function rellenarFormularioPerfil() {
  const form = $("#form-perfil");
  if (!form) return;
  const email = form.elements.email;
  if (!estado.usuario) {
    email.readOnly = false;
    email.classList.remove("solo-lectura");
    return;
  }
  form.elements.nombre.value = estado.usuario.nombre;
  email.value = estado.usuario.email;
  email.readOnly = true;
  email.classList.add("solo-lectura");
  if (estado.perfil) {
    form.elements.altura_cm.value = estado.perfil.altura_cm;
    form.elements.pecho_cm.value = estado.perfil.pecho_cm;
    form.elements.cintura_cm.value = estado.perfil.cintura_cm;
    form.elements.cadera_cm.value = estado.perfil.cadera_cm;
    form.elements.ajuste_preferido.value = estado.perfil.ajuste_preferido;
  }
}

async function iniciarUsuario() {
  const guardado = localStorage.getItem(CLAVE_USUARIO);
  if (!guardado) {
    actualizarChipUsuario();
    actualizarEstadoPerfil();
    return;
  }
  try {
    const usuario = await api("/usuarios/" + guardado);
    estado.usuario = usuario;
    estado.perfil = usuario.perfil || null;
    rellenarFormularioPerfil();
    actualizarChipUsuario();
    actualizarEstadoPerfil();
    await cargarHistorial();
  } catch {
    localStorage.removeItem(CLAVE_USUARIO);
    estado.usuario = null;
    estado.perfil = null;
    actualizarChipUsuario();
    actualizarEstadoPerfil();
  }
}

$("#form-perfil").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const form = evento.currentTarget;
  const datos = new FormData(form);
  const nombre = String(datos.get("nombre") || "").trim();
  const email = String(datos.get("email") || "").trim().toLowerCase();
  const perfil = {
    altura_cm: Number(datos.get("altura_cm")),
    pecho_cm: Number(datos.get("pecho_cm")),
    cintura_cm: Number(datos.get("cintura_cm")),
    cadera_cm: Number(datos.get("cadera_cm")),
    ajuste_preferido: datos.get("ajuste_preferido"),
  };
  const boton = form.querySelector("button[type=submit]");
  boton.disabled = true;
  fijarMensaje("#mensaje-perfil", "Guardando perfil…");
  try {
    const usuario = await api("/usuarios", {
      method: "POST",
      body: JSON.stringify({ nombre, email }),
    });
    localStorage.setItem(CLAVE_USUARIO, String(usuario.id));
    estado.usuario = usuario;
    const perfilGuardado = await api(`/usuarios/${usuario.id}/perfil`, {
      method: "PUT",
      body: JSON.stringify(perfil),
    });
    estado.perfil = perfilGuardado;
    estado.usuario = await api(`/usuarios/${usuario.id}`);
    estado.perfil = estado.usuario.perfil;
    rellenarFormularioPerfil();
    actualizarChipUsuario();
    actualizarEstadoPerfil();
    fijarMensaje("#mensaje-perfil", "Perfil guardado. Ya puedes recomendar tu talla.", "ok");
    await cargarHistorial();
  } catch (err) {
    fijarMensaje("#mensaje-perfil", err.message, "error");
  } finally {
    boton.disabled = false;
  }
});

$("#btn-cambiar-usuario").addEventListener("click", () => {
  if (!confirm("¿Quieres cambiar de usuario? Se borrará este acceso del navegador.")) return;
  localStorage.removeItem(CLAVE_USUARIO);
  window.location.hash = "#perfil";
  window.location.reload();
});

/* ------------------------------ Recomendador ------------------------------ */
async function pedirRecomendacion(tiendaId) {
  if (!estado.usuario || !estado.perfil) {
    fijarMensaje("#mensaje-recomendador", "Completa tu perfil de medidas antes de pedir una recomendación.", "error");
    mostrarPestana("perfil");
    return;
  }
  const ajuste = $("#ajuste-rec").value;
  const cuerpo = { ajuste };
  if (tiendaId !== null) cuerpo.tienda_id = Number(tiendaId);

  const botones = $$("#form-recomendador button");
  botones.forEach((b) => { b.disabled = true; });
  fijarMensaje("#mensaje-recomendador", "Calculando tu talla…");
  try {
    const datos = await api(`/usuarios/${estado.usuario.id}/recomendaciones`, {
      method: "POST",
      body: JSON.stringify(cuerpo),
    });
    pintarResultados(datos);
    const total = datos.recomendaciones.length;
    fijarMensaje(
      "#mensaje-recomendador",
      total === 1
        ? "Recomendación lista y guardada en tu historial."
        : `${total} recomendaciones guardadas en tu historial.`,
      "ok"
    );
    await cargarHistorial();
  } catch (err) {
    fijarMensaje("#mensaje-recomendador", err.message, "error");
  } finally {
    actualizarAvisoPerfil();
  }
}

function pintarResultados(datos) {
  const contenedor = $("#resultados");
  const recomendaciones = datos.recomendaciones || [];
  if (!recomendaciones.length) {
    contenedor.innerHTML = "";
    contenedor.className = "resultados";
    return;
  }
  contenedor.className = "resultados" + (recomendaciones.length > 1 ? " resultados--multiple" : "");
  contenedor.innerHTML = recomendaciones
    .map((rec) => {
      const medidas = [
        ["Pecho", rec.pecho_cm],
        ["Cintura", rec.cintura_cm],
        ["Cadera", rec.cadera_cm],
      ]
        .map(([nombre, valor]) => `<span class="chip-medida"><b>${nombre}</b> ${formatearMedida(valor)} cm</span>`)
        .join("");
      return `<article class="resultado-card">
        <div class="resultado-card__cabecera">
          <div>
            <p class="resultado-card__etiqueta">${esc(rec.tienda.nombre)}</p>
            <h3 class="resultado-card__talla">${esc(rec.talla)}</h3>
          </div>
          <div class="resultado-card__meta">
            <span class="chip-suave">${esc(AJUSTES[rec.ajuste] || rec.ajuste)}</span>
            <span class="chip-suave">Confianza ${Math.round(rec.confianza * 100)} %</span>
          </div>
        </div>
        <p class="resultado-card__detalle">${esc(rec.detalle || "Recomendación guardada en tu historial.")}</p>
        <div class="resultado-card__medidas">${medidas}</div>
        <p class="resultado-card__fecha">${formatearFecha(rec.creado_en)}</p>
      </article>`;
    })
    .join("");

  if (datos.omitidas && datos.omitidas.length) {
    const nombres = datos.omitidas.map((o) => esc(o.tienda_nombre)).join(", ");
    contenedor.insertAdjacentHTML(
      "beforeend",
      `<p class="nota-omitidas">Sin tabla de tallas disponible en: ${nombres}.</p>`
    );
  }
}

$("#form-recomendador").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const tiendaId = $("#tienda-select").value;
  if (!tiendaId) {
    fijarMensaje("#mensaje-recomendador", "No hay tiendas activas para recomendar en este momento.", "error");
    return;
  }
  pedirRecomendacion(tiendaId);
});

$("#btn-todas").addEventListener("click", () => pedirRecomendacion(null));

/* ------------------------------ Historial ------------------------------ */
async function cargarHistorial() {
  if (!estado.usuario) {
    estado.recomendaciones = [];
    pintarHistorial();
    fijarMensaje("#mensaje-historial", "Crea tu perfil para empezar a guardar recomendaciones.");
    return;
  }
  try {
    estado.recomendaciones = await api(`/usuarios/${estado.usuario.id}/recomendaciones?limite=50`);
    pintarHistorial();
    fijarMensaje(
      "#mensaje-historial",
      estado.recomendaciones.length ? "" : "Todavía no tienes recomendaciones guardadas."
    );
  } catch (err) {
    fijarMensaje("#mensaje-historial", "No se pudo cargar el historial: " + err.message, "error");
  }
}

function pintarHistorial() {
  const cuerpo = $("#tabla-historial");
  if (!estado.recomendaciones.length) {
    cuerpo.innerHTML = `<tr><td colspan="7" class="vacio">Aún no hay recomendaciones. Crea tu perfil y pide tu primera talla.</td></tr>`;
    return;
  }
  cuerpo.innerHTML = estado.recomendaciones
    .map(
      (r) => `<tr>
        <td>${formatearFecha(r.creado_en)}</td>
        <td><strong>${esc(r.tienda.nombre)}</strong><br><small>${esc(r.tienda.sector)}</small></td>
        <td><span class="talla-badge">${esc(r.talla)}</span></td>
        <td>${esc(AJUSTES[r.ajuste] || r.ajuste)}</td>
        <td><small>Pecho ${formatearMedida(r.pecho_cm)} · Cintura ${formatearMedida(r.cintura_cm)} · Cadera ${formatearMedida(r.cadera_cm)} cm</small></td>
        <td>${Math.round(r.confianza * 100)} %</td>
        <td><button class="btn btn--peligro btn--sm" data-accion="borrar-recomendacion" data-id="${r.id}">Borrar</button></td>
      </tr>`
    )
    .join("");
}

$("#btn-recargar-historial").addEventListener("click", cargarHistorial);

$("#tabla-historial").addEventListener("click", async (evento) => {
  const boton = evento.target.closest("button[data-accion='borrar-recomendacion']");
  if (!boton || !estado.usuario) return;
  if (!confirm("¿Quieres borrar esta recomendación del historial?")) return;
  try {
    await api(`/usuarios/${estado.usuario.id}/recomendaciones/${boton.dataset.id}`, { method: "DELETE" });
    await cargarHistorial();
    fijarMensaje("#mensaje-historial", "Recomendación borrada.", "ok");
  } catch (err) {
    fijarMensaje("#mensaje-historial", err.message, "error");
  }
});

/* ------------------------------ FAQ ------------------------------ */
async function cargarFaq() {
  const lista = $("#faq-lista");
  if (!lista) return;
  try {
    const preguntas = await api("/faq");
    if (!preguntas.length) {
      lista.innerHTML = "";
      fijarMensaje("#mensaje-faq", "Todavía no hay preguntas disponibles.");
      return;
    }
    lista.innerHTML = preguntas
      .map(
        (item) => `<li>
          <details class="faq-item">
            <summary>${esc(item.pregunta)}</summary>
            <p>${esc(item.respuesta)}</p>
          </details>
        </li>`
      )
      .join("");
    fijarMensaje("#mensaje-faq", "");
  } catch (err) {
    fijarMensaje("#mensaje-faq", "No se pudieron cargar las preguntas: " + err.message, "error");
  }
}

/* ------------------------------ Tiendas ------------------------------ */
const formTienda = $("#form-tienda");

async function cargarTiendas() {
  try {
    estado.tiendas = await api("/tiendas");
    pintarTablaTiendas();
    rellenarSelectTiendas();
  } catch (err) {
    fijarMensaje("#mensaje", "No se pudo cargar la lista de tiendas: " + err.message, "error");
  }
}

function rellenarSelectTiendas() {
  const select = $("#tienda-select");
  const activas = estado.tiendas.filter((t) => t.activa);
  if (!activas.length) {
    select.innerHTML = `<option value="">No hay tiendas activas</option>`;
    select.disabled = true;
  } else {
    const anterior = select.value;
    select.disabled = false;
    select.innerHTML = activas
      .map((t) => `<option value="${t.id}">${esc(t.nombre)} · ${esc(t.sector)}</option>`)
      .join("");
    if (anterior && activas.some((t) => String(t.id) === anterior)) select.value = anterior;
  }
  actualizarAvisoPerfil();
}

function pintarTablaTiendas() {
  const cuerpo = $("#tabla-tiendas");
  if (!estado.tiendas.length) {
    cuerpo.innerHTML = `<tr><td colspan="6" class="vacio">Aún no hay tiendas. Añade la primera con el formulario.</td></tr>`;
    return;
  }
  cuerpo.innerHTML = estado.tiendas
    .map(
      (t) => `<tr>
        <td><strong>${esc(t.nombre)}</strong><br><small>${esc(t.sitio_web)}</small></td>
        <td>${esc(t.sector)}</td>
        <td>${esc(PLANES[t.plan] || t.plan)}</td>
        <td>${esc(t.contacto_email)}</td>
        <td><span class="estado ${t.activa ? "on" : "off"}">${t.activa ? "Activa" : "Inactiva"}</span></td>
        <td>
          <button class="btn btn--secundario btn--sm" data-accion="editar" data-id="${t.id}">Editar</button>
          <button class="btn btn--peligro btn--sm" data-accion="eliminar" data-id="${t.id}">Eliminar</button>
        </td>
      </tr>`
    )
    .join("");
}

function resetFormTienda() {
  formTienda.reset();
  formTienda.elements.id.value = "";
  $("#guardar").textContent = "Añadir tienda";
  $("#cancelar").hidden = true;
}

formTienda.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const datos = new FormData(formTienda);
  const cuerpo = {
    nombre: String(datos.get("nombre") || "").trim(),
    sitio_web: String(datos.get("sitio_web") || "").trim(),
    sector: String(datos.get("sector") || "").trim(),
    plan: datos.get("plan"),
    contacto_email: String(datos.get("contacto_email") || "").trim(),
    activa: formTienda.elements.activa.checked,
  };
  const id = datos.get("id");
  try {
    if (id) {
      await api("/tiendas/" + id, { method: "PUT", body: JSON.stringify(cuerpo) });
      fijarMensaje("#mensaje", "Tienda actualizada.", "ok");
    } else {
      await api("/tiendas", { method: "POST", body: JSON.stringify(cuerpo) });
      fijarMensaje("#mensaje", "Tienda añadida.", "ok");
    }
    resetFormTienda();
    await cargarTiendas();
  } catch (err) {
    fijarMensaje("#mensaje", err.message, "error");
  }
});

$("#cancelar").addEventListener("click", () => {
  resetFormTienda();
  fijarMensaje("#mensaje", "");
});

$("#tabla-tiendas").addEventListener("click", async (evento) => {
  const boton = evento.target.closest("button[data-accion]");
  if (!boton) return;
  const tienda = estado.tiendas.find((t) => t.id === Number(boton.dataset.id));
  if (!tienda) return;

  if (boton.dataset.accion === "editar") {
    formTienda.elements.id.value = tienda.id;
    formTienda.elements.nombre.value = tienda.nombre;
    formTienda.elements.sitio_web.value = tienda.sitio_web;
    formTienda.elements.sector.value = tienda.sector;
    formTienda.elements.plan.value = tienda.plan;
    formTienda.elements.contacto_email.value = tienda.contacto_email;
    formTienda.elements.activa.checked = tienda.activa;
    $("#guardar").textContent = "Guardar cambios";
    $("#cancelar").hidden = false;
    formTienda.scrollIntoView({ behavior: "smooth", block: "center" });
    formTienda.elements.nombre.focus();
  } else if (confirm(`¿Eliminar la tienda «${tienda.nombre}»? También se borrarán sus recomendaciones guardadas.`)) {
    try {
      await api("/tiendas/" + tienda.id, { method: "DELETE" });
      fijarMensaje("#mensaje", "Tienda eliminada.", "ok");
      await cargarTiendas();
      await cargarHistorial();
    } catch (err) {
      fijarMensaje("#mensaje", err.message, "error");
    }
  }
});

/* ------------------------------ Arranque ------------------------------ */
async function iniciar() {
  iniciarNavegacion();
  actualizarChipUsuario();
  actualizarEstadoPerfil();
  cargarFaq();
  await cargarTiendas();
  await iniciarUsuario();
}

iniciar();
