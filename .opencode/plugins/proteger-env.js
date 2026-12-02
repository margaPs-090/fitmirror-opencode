import { Plugin } from "@opencode/plugin"

// Herramientas que leen contenido de archivos. Se comparan por sufijo para
// cubrir también las variantes expuestas por el MCP de filesystem.
const HERRAMIENTAS_LECTURA = [
  "read",
  "grep",
  "read_text_file",
  "read_file",
  "read_media_file",
  "read_multiple_files",
]

// Campos de la entrada que contienen rutas en cada herramienta de lectura.
const CAMPOS_RUTA = ["path", "filePath", "file_path", "paths", "files", "archivo", "ruta"]

function esHerramientaLectura(nombre) {
  return HERRAMIENTAS_LECTURA.some((herramienta) => nombre === herramienta || nombre.endsWith(`_${herramienta}`))
}

// Devuelve true si el texto apunta a un archivo llamado exactamente ".env"
// (o a un patrón glob que lo incluya), sin confundirlo con .env.example.
function esRutaEnv(texto) {
  if (typeof texto !== "string" || texto.trim() === "") return false

  // Separa por espacios, operadores de shell, comillas y "=" para detectar
  // formas como `cat .env`, `--env-file=.env` o `ENV_FILE=./.env`.
  const piezas = texto
    .split(/[\s;&|()<>,'"`]+|=/)
    .map((pieza) => pieza.replace(/^["'`]+|["'`]+$/g, ""))
    .filter(Boolean)

  return piezas.some((pieza) => {
    const base = pieza.split(/[\\/]/).pop() || ""
    if (base === ".env") return true
    if (/^\.env[*?]+$/.test(base)) return true
    return /[*?]/.test(base) && base.endsWith(".env")
  })
}

function rutasDeEntrada(herramienta, entrada) {
  if (!entrada || typeof entrada !== "object") return []

  const valores = []
  const agregar = (valor) => {
    if (typeof valor === "string") valores.push(valor)
    else if (Array.isArray(valor)) valor.forEach(agregar)
  }

  for (const campo of CAMPOS_RUTA) agregar(entrada[campo])

  // En grep, el campo include puede seleccionar archivos .env.
  if (herramienta === "grep" || herramienta.endsWith("_grep")) agregar(entrada.include)

  return valores
}

function lanzarError() {
  throw new Error(
    "Acceso bloqueado: el archivo .env está protegido. Usa .env.example como plantilla y no leas ni muestres secretos.",
  )
}

export default Plugin.define({
  id: "proteger-env",
  async setup(ctx) {
    await ctx.tool.hook("execute.before", (event) => {
      const herramienta = event.tool
      const entrada = event.input

      if (esHerramientaLectura(herramienta)) {
        if (rutasDeEntrada(herramienta, entrada).some(esRutaEnv)) lanzarError()
        return
      }

      // El shell también puede leer el archivo con cat, source, grep, etc.
      if (herramienta === "shell" && entrada && typeof entrada === "object") {
        if (esRutaEnv(entrada.command)) lanzarError()
      }
    })
  },
})
