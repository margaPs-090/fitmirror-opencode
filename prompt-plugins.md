Crea tres plugins locales de OpenCode en .opencode/plugins/ siguiendo la documentación oficial https://opencode.ai/docs/plugins (archivos .js que exportan una función async con hooks).

1) proteger-env.js: con el hook tool.execute.before, bloquea cualquier lectura de archivos .env y lanza un error en español explicando que está protegido.
2) registro-herramientas.js: con el hook tool.execute.after, añade una línea a .opencode/registro.log con la fecha y el nombre de cada herramienta ejecutada.
3) aviso-fin.js: cuando la sesión termina (evento session.idle), muestra una notificación de escritorio. Estoy en Linux, así que usa notify-send y, si no está disponible, escribe el aviso en el mismo registro.log.

Al terminar, explícame en una línea qué hace cada plugin.