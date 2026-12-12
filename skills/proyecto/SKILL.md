---
name: proyecto
description: 🦥 Te explica tu proyecto o carpeta entera sin que leas una línea: qué es, cómo está armado, qué falta y qué hacer ahora
argument-hint: "[opcional: carpeta; por defecto la actual]"
disable-model-invocation: true
allowed-tools: Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*") Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*") Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*" *)
---

Modo **proyecto** de Perezoso 🦥 — Claude lee por el usuario para que no tenga que leer nada.

1. Lee las instrucciones de la skill principal en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/SKILL.md` (salvo que ya estén cargadas) y síguelas. Sus scripts están en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/` (úsala como carpeta `S` de esa skill).
2. Encuentra el documento con el **Paso 0** de esa skill, sin pedirle rutas al usuario. Aquí el "documento" es una carpeta: la que indique el usuario o, si no indica nada, la carpeta actual. No uses el buscador salvo que nombre una carpeta que no está aquí.
3. Aplica el modo **proyecto**: `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/modos/proyecto.md`.

Lo que escribió el usuario (puede ser una ruta, un nombre aproximado, un tema o instrucciones extra): $ARGUMENTS

Si no escribió nada, no preguntes de entrada: busca el documento (lo que copió, la carpeta actual, lo que abrió hace poco) y aplica las reglas de confianza del Paso 0.

**Sin pedir permiso a cada paso:** llama a los scripts con la ruta completa entre comillas, tal cual: `python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/NOMBRE.py" …` (`python3` en Mac/Linux). Así quedan aprobados de antemano.
