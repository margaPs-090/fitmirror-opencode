import { appendFile, mkdir } from "node:fs/promises"
import { dirname, join } from "node:path"
import { Plugin } from "@opencode/plugin"

export default Plugin.define({
  id: "registro-herramientas",
  async setup(ctx) {
    const archivo = join(ctx.location.directory, ".opencode", "registro.log")

    await ctx.tool.hook("execute.after", async (event) => {
      const linea = `${new Date().toISOString()}\t${event.tool}\n`

      try {
        await mkdir(dirname(archivo), { recursive: true })
        await appendFile(archivo, linea, "utf8")
      } catch {
        // Un fallo de escritura no debe interrumpir la herramienta ejecutada.
      }
    })
  },
})
