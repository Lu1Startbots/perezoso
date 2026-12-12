---
name: resumen
description: 🦥 Resumen de 1 minuto de un documento de requerimientos
argument-hint: "[opcional: nombre aproximado, tema o ruta]"
disable-model-invocation: true
allowed-tools: Read(${CLAUDE_PLUGIN_ROOT}/**) Read(~/.perezoso/textos/**) Edit(~/.perezoso/textos/**) Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/buscar_documento.py" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/buscar_documento.py" *) Bash(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/buscar_documento.py" *) Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/extraer_texto.py" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/extraer_texto.py" *) Bash(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/extraer_texto.py" *) Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/detectar_ambiguedades.py" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/detectar_ambiguedades.py" *) Bash(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/detectar_ambiguedades.py" *) Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/comparar_versiones.py" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/comparar_versiones.py" *) Bash(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/comparar_versiones.py" *) PowerShell(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/buscar_documento.py" *) PowerShell(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/buscar_documento.py" *) PowerShell(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/buscar_documento.py" *) PowerShell(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/extraer_texto.py" *) PowerShell(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/extraer_texto.py" *) PowerShell(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/extraer_texto.py" *) PowerShell(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/detectar_ambiguedades.py" *) PowerShell(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/detectar_ambiguedades.py" *) PowerShell(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/detectar_ambiguedades.py" *) PowerShell(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/comparar_versiones.py" *) PowerShell(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/comparar_versiones.py" *) PowerShell(py "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/comparar_versiones.py" *)
---

Modo **resumen** de Perezoso 🦥 — Claude lee por el usuario para que no tenga que leer nada.

1. Lee las instrucciones de la skill principal en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/SKILL.md` (salvo que ya estén cargadas) y síguelas. Sus scripts están en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/` (úsala como carpeta `S` de esa skill).
2. Encuentra el documento con el **Paso 0** de esa skill, sin pedirle rutas al usuario.
3. Aplica el modo **resumen**: `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/modos/resumen.md`.

Lo que escribió el usuario (puede ser una ruta, un nombre aproximado, un tema o instrucciones extra): $ARGUMENTS

Si no escribió nada, no preguntes de entrada: busca el documento (lo que copió, la carpeta actual, lo que abrió hace poco) y aplica las reglas de confianza del Paso 0.

**Sin pedir permiso a cada paso:** llama a los scripts con la ruta completa entre comillas, tal cual: `python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/NOMBRE.py" …` (`python3` en Mac/Linux), una llamada por comando, sin `&&` ni `;`. Así leer, buscar, revisar y comparar ya están aprobados; crear audio (`hablar.py`) sí pide permiso.
