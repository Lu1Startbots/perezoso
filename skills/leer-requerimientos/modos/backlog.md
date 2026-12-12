# Modo backlog (Jira, Trello, GitHub, Linear, Azure DevOps, Notion…)

1. Parte de las historias (modo historias) o, si el usuario lo quiere rápido, de una tarea por requerimiento.
2. Genera un **CSV UTF-8 con BOM** (así Excel muestra bien tildes y ñ), separado por comas, con todos los campos entre comillas dobles. Con Python: módulo `csv`, `encoding="utf-8-sig"`, `quoting=csv.QUOTE_ALL`.
   Columnas base: `Tipo, Título, Descripción, Criterios de aceptación, Prioridad, Estimación, Etiquetas, Épica, Fuente`.
3. Adáptalo a la herramienta que diga el usuario (si no dice, entrega el genérico y explica cómo importarlo):
   - **Jira:** importador de CSV (en el proyecto o en la administración del sistema). El asistente deja mapear columnas: Tipo → Issue Type (Epic/Story/Task), Título → Summary, Descripción → Description, Prioridad → Priority, Etiquetas → Labels (sin espacios).
   - **Azure DevOps:** Boards → Work items → Importar desde CSV. Usa encabezados en inglés: `Work Item Type, Title, Description, Priority, Tags` (Priority de 1 a 4).
   - **Linear, Notion, Asana, ClickUp, Monday:** importan CSV con mapeo de columnas; el genérico sirve.
   - **Trello:** no importa CSV de forma nativa. Si en esta sesión hay un conector de Trello, ofrece crear las tarjetas; si no, entrega una lista Markdown por columna para copiar.
   - **GitHub Issues:** genera un script (`crear-issues.ps1` o `.sh`) con una línea `gh issue create --title "…" --body-file … --label "…"` por historia, para que el usuario lo revise y lo ejecute él.
4. Guarda el archivo junto al documento como `<doc>.perezoso-backlog.csv` (y el script, si aplica) y di la ruta. En el chat muestra solo el resumen: cuántas épicas, historias y tareas, más las 5 primeras filas.
5. **Nunca crees tarjetas, issues ni tickets** en una herramienta conectada sin que el usuario lo pida y confirme cuántos y en qué proyecto o tablero. Crear en masa es difícil de deshacer.
