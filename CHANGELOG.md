# Cambios

## 1.0.3 — 2026-12-12
- Ahora sí, cero permisos para leer: probado como usuario nuevo, la 1.0.2 todavía pedía permiso para abrir las instrucciones del propio plugin. Cada comando deja aprobado solo esto: los archivos del plugin, sus 4 scripts de lectura (buscar, extraer, revisar, comparar) y la carpeta `~/.perezoso/textos/`. Leer fuera de eso sigue bloqueado.
- Crear audio (`hablar.py`) vuelve a pedir permiso, porque según la voz el guion puede ir a internet.
- Los textos extraídos, el texto copiado y las comparaciones se guardan en `~/.perezoso/textos/` y se borran solos a los 7 días.
- `/perezoso:escuchar` deja el audio junto a tu documento. `hablar.py --guardar` acepta una ruta sin extensión y pone la que toca según la voz.
- El agente para documentos enormes usa la misma carpeta.

## 1.0.2 — 2026-12-12
- Sin permisos a cada paso: los comandos y la skill dejan aprobados de antemano solo los scripts del propio plugin (`allowed-tools`). Lo demás sigue pidiendo permiso.
- `/perezoso:copiado` acepta textos cortos (un mensaje o un correo breve), no solo textos largos.
- La voz dice la duración real de audios cortos ("~10 s" en vez de "~1 min").
- README y página: cómo actualizar desde la terminal.

## 1.0.1 — 2026-12-12
- El buscador ahora encuentra el documento de ejemplo del plugin (`/perezoso:leer soda` o "léeme el ejemplo") aunque estés en cualquier carpeta. Solo aparece si lo pides: nunca le gana a tus documentos.

## 1.0.0 — 2026-12-12
Primera versión para la comunidad.
- Skill `leer-requerimientos` que se activa sola al hablar de documentos o de "pereza de leer".
- Buscador sin rutas: portapapeles, carpeta actual, recientes, Descargas, Escritorio, Documentos, OneDrive e iCloud; por nombre aproximado, por contenido y eligiendo la versión más nueva.
- Extractor de texto con solo Python estándar: Word, Excel, PowerPoint, LibreOffice, HTML, RTF, texto y PDF.
- Modos: informe, resumen, proyecto, preguntas, historias, riesgos, estimar, comparar, backlog, escuchar, explicar, checklist.
- 15 comandos `/perezoso:…`, agente `auditor-requerimientos`, detector de ambigüedades y comparador de versiones.
- Lectura en voz alta con voz a elegir (`/perezoso:voz`): sistema, Edge neural, Piper local, servidor con API estilo OpenAI (VoiceStudio, Kokoro-FastAPI, LocalAI…) o cualquier comando; preferencia guardada y caída automática a la voz del sistema.
- Documento demo ficticio en dos versiones.
- Página del proyecto en español e inglés, README en inglés, guía para contribuir, plantillas de issues y PR, y acción que adjunta `perezoso-skill.zip` a cada release.
