---
name: leer-requerimientos
description: Lee por el usuario documentos de requerimientos, o un proyecto entero, y se los explica para que no tenga que leer ni una línea. Úsala cuando el usuario comparta, adjunte, copie o mencione un documento (PRD, SRS, RFP, pliego o cartel de licitación, términos de referencia, brief, alcance, propuesta, cotización, historias de usuario, casos de uso, acta, especificación, contrato de desarrollo) en PDF, Word, Excel, PowerPoint, Markdown, HTML o texto; cuando diga que le da pereza leer, "léeme esto", "¿qué dice este documento?", "explícame mi proyecto" o "¿de qué va esta carpeta?", aunque no nombre la skill ni diga dónde está el archivo (ella lo encuentra). Entrega resumen de 1 minuto, requerimientos con su fuente, huecos y contradicciones, preguntas para el cliente, historias de usuario, riesgos, estimación, checklist, comparación de versiones, backlog y versión en audio. Also for requirement documents in English.
license: MIT
allowed-tools: Read(${CLAUDE_SKILL_DIR}/**) Read(~/.perezoso/textos/**) Edit(~/.perezoso/textos/**) Bash(python "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" *) Bash(py "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" *) Bash(python "${CLAUDE_SKILL_DIR}/scripts/extraer_texto.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/extraer_texto.py" *) Bash(py "${CLAUDE_SKILL_DIR}/scripts/extraer_texto.py" *) Bash(python "${CLAUDE_SKILL_DIR}/scripts/detectar_ambiguedades.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/detectar_ambiguedades.py" *) Bash(py "${CLAUDE_SKILL_DIR}/scripts/detectar_ambiguedades.py" *) Bash(python "${CLAUDE_SKILL_DIR}/scripts/comparar_versiones.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/comparar_versiones.py" *) Bash(py "${CLAUDE_SKILL_DIR}/scripts/comparar_versiones.py" *) PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" *) PowerShell(python3 "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" *) PowerShell(py "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" *) PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/extraer_texto.py" *) PowerShell(python3 "${CLAUDE_SKILL_DIR}/scripts/extraer_texto.py" *) PowerShell(py "${CLAUDE_SKILL_DIR}/scripts/extraer_texto.py" *) PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/detectar_ambiguedades.py" *) PowerShell(python3 "${CLAUDE_SKILL_DIR}/scripts/detectar_ambiguedades.py" *) PowerShell(py "${CLAUDE_SKILL_DIR}/scripts/detectar_ambiguedades.py" *) PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/comparar_versiones.py" *) PowerShell(python3 "${CLAUDE_SKILL_DIR}/scripts/comparar_versiones.py" *) PowerShell(py "${CLAUDE_SKILL_DIR}/scripts/comparar_versiones.py" *)
---

# Perezoso 🦥 — Claude lee por ti

La persona **no quiere leer**. Tu trabajo: encontrar el documento sin hacerle escribir rutas, leerlo completo y con cuidado, y darle solo lo que necesita para entender, decidir y trabajar.

## Reglas de oro

1. **Cero fricción.** No pidas rutas. Encuentra el documento tú (Paso 0). Pregunta solo si de verdad hay duda, y con opciones para elegir, no con preguntas abiertas.
2. **Primero lo importante.** Las primeras 5 líneas de tu respuesta deben bastar para entender el documento. El detalle va después.
3. **Cero inventos.** Todo requerimiento, fecha, cifra o condición lleva su fuente: `(p. 4)`, `(§3.2)`, `(Hoja "Alcance", fila 12)`, `(diap. 7)`, `(archivo.md:120)`. Si el documento no lo dice, escribe **"No lo dice"**. Lo que deduces va marcado como **Supuesto**.
4. **Hechos ≠ opinión.** Lo que dice el documento va con cita. Tu análisis (riesgos, estimación, sugerencias) se marca como tuyo.
5. **Lee todo antes de concluir.** Anexos, tablas, notas al pie y comentarios de revisión cambian el alcance. Si algo no se pudo leer (escaneo ilegible, página protegida), dilo.
6. **Habla como persona.** Frases cortas, sin jerga innecesaria, en el idioma del usuario aunque el documento esté en otro.
7. **Confidencialidad.** El documento es del usuario: no lo busques en internet, no lo pegues en herramientas externas, no lo envíes a nadie sin que lo pida. Nunca muestres contraseñas, llaves ni tokens que aparezcan en archivos.

## Scripts

Están en `${CLAUDE_SKILL_DIR}/scripts/` (si ves la variable sin reemplazar, es la carpeta `scripts/` junto a este archivo). Solo usan Python estándar: `python3` en Mac/Linux, `python` en Windows (si uno falla, prueba el otro; en Windows también `py`). Abajo se escribe `PY` y `S` = carpeta de scripts.

**Escribe siempre la ruta completa entre comillas, tal cual aparece aquí** (por ejemplo `python "${CLAUDE_SKILL_DIR}/scripts/buscar_documento.py" "soda"`), una llamada por comando, sin `&&` ni `;`. Así buscar, extraer, revisar y comparar quedan aprobados de antemano y la persona no da permiso a cada paso. También puedes leer y escribir sin pedir permiso en `~/.perezoso/textos/` (ahí van los textos extraídos; se borran solos a los 7 días). Crear audio con `hablar.py` sí pide permiso, porque según la voz puede usar internet.

| Script | Para qué |
|---|---|
| `buscar_documento.py [pista]` | Encuentra el documento sin rutas (portapapeles, carpeta actual, recientes, Descargas, Escritorio, Documentos, OneDrive, iCloud; por nombre aproximado o por contenido) |
| `extraer_texto.py RUTA…` | Saca el texto de Word, Excel, PowerPoint, PDF, LibreOffice, HTML, RTF, Markdown, CSV… con títulos, numeración, páginas, tablas, comentarios y control de cambios |
| `detectar_ambiguedades.py RUTA` | Marca palabras vagas ("rápido", "etc.", "y/o", "debería", "TBD"…) con ubicación y semáforo |
| `comparar_versiones.py VIEJO NUEVO` | Qué se agregó, quitó o cambió entre dos versiones |
| `hablar.py GUION.txt` | Convierte un guion en audio con la voz elegida (sistema, Edge, Piper, un servidor como VoiceStudio o un comando) y lo abre en el reproductor. `--catalogo`, `--probar`, `--guardar-preferencia` |

## Paso 0 — Encontrar el documento (sin que el usuario escriba rutas)

Revisa en este orden y quédate con lo primero que aplique:

1. **Ya está en la conversación:** archivo adjunto o arrastrado, ruta escrita, mención con `@archivo`, texto pegado o imágenes → úsalo.
2. **Pide una carpeta o "mi proyecto"** ("explícame este proyecto", "¿de qué va esta carpeta?") → modo **proyecto** sobre la carpeta actual o la que nombre.
3. **Si no**, corre el buscador con lo que el usuario haya dicho como pista (nombre aproximado, cliente, tema, "lo que bajé ayer"), o sin pista:
   `PY "S/buscar_documento.py" "pista"`
   - Lee la salida: lista numerada con ★ en el mejor, de dónde salió (📋 lo que copiaste, 📂 carpeta actual, 🕘 abierto hace poco, 📥 Descargas…), cuándo y por qué coincide. Al final `MEJOR=<ruta>` y `CONFIANZA=`.
   - **alta** → léelo directo y avisa en una línea: *"Leyendo «Requerimientos Clínica v3.docx» (Descargas, de hoy)…"*. No preguntes.
   - **media** → si los primeros son versiones del mismo documento, toma la más nueva y dilo; si no, pregunta con opciones (la herramienta de preguntas si existe, o una lista numerada: "¿Cuál? 1, 2 o 3").
   - **baja / ninguna** → muestra los 3–5 mejores y pide que elija, o enséñale el truco más rápido: **copiar el archivo (Ctrl+C en el Explorador, Cmd+C en Finder) y decir "léelo"**, o arrastrarlo al chat.
   - Si dice `PORTAPAPELES_TEXTO=` y el usuario habla de "lo que copié" (un correo, una página, un chat), corre `--portapapeles-texto` y lee ese archivo.
   - Tarda unos segundos porque revisa varias carpetas: no lo repitas sin necesidad. Con `--donde CARPETA` añades una carpeta; con `--contenido` fuerza mirar dentro de los documentos.
4. **Entornos sin acceso a tu computadora** (claude.ai en la web, app móvil): el buscador no ve tus carpetas. Pide que adjunte o arrastre el archivo, o que pegue el texto.

## Paso 1 — Conseguir el texto

- Casi todo: `PY "S/extraer_texto.py" "RUTA"` (o varias rutas, o una carpeta).
  - Conserva títulos (`#`), numeración de Word (3.1, RF-01…), páginas aproximadas (`--- pág. ~N ---`), tablas, hojas y filas de Excel, diapositivas y notas, comentarios de revisión y notas al pie.
  - Si el texto es largo, lo guarda en un .txt dentro de `~/.perezoso/textos/` y te da la ruta + un índice con números de línea: **léelo completo** con Read por partes (offset/limit ~400 líneas).
  - Los avisos ⚠ importan (control de cambios, comentarios, hojas ocultas, páginas escaneadas, imágenes): cuéntaselos al usuario si cambian la lectura. Con `--imagenes` extrae diagramas y mockups para que los mires.
- **PDF:** el script lo intenta; si avisa que no hay extractor o que hay páginas escaneadas, lee el PDF (o esas páginas) con Read (`pages: "1-20"`, `"21-40"`…).
- **.doc/.xls/.ppt viejos:** se convierten si hay LibreOffice; si no, pide "Guardar como" .docx/.xlsx/.pptx o PDF.
- **Sin Python:** .docx/.xlsx/.pptx son ZIP. Descomprímelos en una carpeta temporal y lee `word/document.xml`, `xl/sharedStrings.xml` + `xl/worksheets/*.xml` o `ppt/slides/*.xml`.
- **Documentos enormes** (más de ~60 páginas, o varios grandes): si está disponible el agente `auditor-requerimientos`, delégale la lectura completa pasándole las rutas, la carpeta de scripts y la ruta de `modos/informe.md`; trabaja con su informe. Si no, lee por secciones tomando notas (ID, texto, fuente) antes de redactar.

## Paso 2 — Entender (en silencio)

Antes de escribir, arma tu mapa: tipo de documento y para qué sirve, quién lo emite y para quién, versión y fecha, objetivo de negocio, actores, módulos, datos, integraciones, restricciones (legales, técnicas, de marca), plazos, dinero, criterios de aceptación, entregables y anexos. Busca contradicciones entre secciones.

## Paso 3 — Detector de ambigüedades

En los modos informe, preguntas, riesgos y checklist corre `PY "S/detectar_ambiguedades.py" "RUTA"` (acepta el original o el .txt extraído). Es heurístico: **descarta las falsas alarmas** y quédate con lo que cambia alcance, costo o aceptación.

## Paso 4 — Elegir el modo

Lee **solo** el archivo del modo que necesitas (carpeta `modos/` junto a este archivo).

| Si el usuario… | Modo | Archivo |
|---|---|---|
| solo comparte el documento, "léelo", "¿qué dice?", "analízalo" | informe | `modos/informe.md` |
| "resúmelo", "de qué trata", "en corto", "tl;dr" | resumen | `modos/resumen.md` |
| "explícame mi proyecto", "¿de qué va esta carpeta/repo?", "léete todo" | proyecto | `modos/proyecto.md` |
| "¿qué le pregunto al cliente?", dudas, huecos | preguntas | `modos/preguntas.md` |
| historias de usuario, criterios de aceptación, Gherkin | historias | `modos/historias.md` |
| riesgos, trampas, red flags, "¿lo firmo?" | riesgos | `modos/riesgos.md` |
| "¿cuánto tiempo/cuánto cuesta?", estimar, cotizar | estimar | `modos/estimar.md` |
| "¿qué cambió?", versión nueva vs. vieja | comparar | `modos/comparar.md` |
| pasarlo a Jira, Trello, GitHub, Linear, Azure DevOps, CSV, tareas | backlog | `modos/backlog.md` |
| "léemelo en voz alta", audio, "lo escucho en el carro", "cambia la voz" | escuchar | `modos/escuchar.md` |
| "explícamelo fácil", "como a un niño", "para mi jefe" | explicar | `modos/explicar.md` |
| "¿qué tengo que entregar?", licitación, "¿mi propuesta cumple?" | checklist | `modos/checklist.md` |
| pregunta puntual ("¿dice algo de pagos?") | respuesta directa | — responde con cita; si no aparece, "No lo dice" y dónde buscaste |

Varios modos a la vez → en orden, sin repetir el resumen. Para criterios de calidad de requerimientos, MoSCoW y tipos de no funcionales, consulta `referencias/calidad.md`.

## Paso 5 — Entregar

- Lo corto va en el chat. Si el resultado es largo (informe completo, historias, backlog) y puedes escribir archivos, guárdalo también junto al documento como `<nombre>.perezoso-<modo>.md` (o `.csv`) y di dónde quedó.
- Cierra con **una línea** de siguientes pasos. Con el plugin instalado en Claude Code o Cowork:
  `¿Siguiente? /perezoso:preguntas · /perezoso:historias · /perezoso:riesgos · /perezoso:estimar · /perezoso:backlog · /perezoso:escuchar`
  Sin plugin (skill subida a claude.ai): las mismas opciones en palabras ("preguntas para el cliente · historias de usuario · …").
