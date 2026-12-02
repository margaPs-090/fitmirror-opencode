// Plugin: bloquea comandos peligrosos para el proyecto FitMirror AI
import { Plugin } from "@opencode/plugin"

const PROHIBIDOS = [
  "rm -rf",
  "docker compose down -v",
  "docker-compose down -v",
  "git push --force",
  "git push -f",
]

// La herramienta de terminal se llama "shell" en este cliente, pero se admite
// también "bash" por si otra interfaz la expone con ese nombre.
const HERRAMIENTAS_TERMINAL = ["shell", "bash"]

function comandoDeEntrada(entrada) {
  if (!entrada || typeof entrada !== "object") return ""
  const comando = entrada.command ?? entrada.cmd ?? ""
  return typeof comando === "string" ? comando : ""
}

export default Plugin.define({
  id: "proteger-comandos",
  async setup(ctx) {
    await ctx.tool.hook("execute.before", (event) => {
      if (!HERRAMIENTAS_TERMINAL.includes(event.tool)) return

      // Normaliza espacios repetidos para detectar variantes como "rm  -rf".
      const comando = comandoDeEntrada(event.input).replace(/\s+/g, " ")

      for (const prohibido of PROHIBIDOS) {
        if (comando.includes(prohibido)) {
          throw new Error(
            `Comando bloqueado por el plugin proteger-comandos: "${prohibido}" no está permitido en este proyecto.`,
          )
        }
      }
    })
  },
})
