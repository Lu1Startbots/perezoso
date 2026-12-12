---
name: copiado
description: 🦥 Lee lo que copiaste — un archivo (Ctrl+C en el Explorador / Cmd+C en Finder) o un texto de un correo, chat o página — y te lo explica
argument-hint: "[opcional: qué quieres que haga con eso]"
disable-model-invocation: true
allowed-tools: Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*") Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*") Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*" *)
---

Perezoso 🦥 — leer lo que el usuario copió.

1. Lee las instrucciones de la skill principal en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/SKILL.md` (salvo que ya estén cargadas). Scripts en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/`.
2. Corre `buscar_documento.py` sin pista. Si el primer candidato viene de "📋 lo que copiaste", léelo directo.
3. Si no hay archivo copiado pero aparece `PORTAPAPELES_TEXTO=`, corre `buscar_documento.py --portapapeles-texto` y lee el archivo que indique.
4. Si el portapapeles está vacío, explícale en una línea: "Selecciona el archivo y presiona Ctrl+C (Cmd+C en Mac), o copia el texto, y vuelve a escribir /perezoso:copiado".
5. Por defecto aplica el modo **informe** (`${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/modos/informe.md`); si es un texto corto (un correo, un mensaje), usa el modo **resumen**.

Instrucciones extra del usuario: $ARGUMENTS

**Sin pedir permiso a cada paso:** llama a los scripts con la ruta completa entre comillas, tal cual: `python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/NOMBRE.py" …` (`python3` en Mac/Linux). Así quedan aprobados de antemano.
