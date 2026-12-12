---
name: estimar
description: 🦥 Estimación orientativa de esfuerzo y plazo (y costo si das tu tarifa)
argument-hint: "[opcional: documento] [tarifa por hora o tamaño del equipo]"
disable-model-invocation: true
---

Modo **estimar** de Perezoso 🦥 — Claude lee por el usuario para que no tenga que leer nada.

1. Lee las instrucciones de la skill principal en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/SKILL.md` (salvo que ya estén cargadas) y síguelas. Sus scripts están en `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/` (úsala como carpeta `S` de esa skill).
2. Encuentra el documento con el **Paso 0** de esa skill, sin pedirle rutas al usuario.
3. Aplica el modo **estimar**: `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/modos/estimar.md`.

Lo que escribió el usuario (puede ser una ruta, un nombre aproximado, un tema o instrucciones extra): $ARGUMENTS

Si no escribió nada, no preguntes de entrada: busca el documento (lo que copió, la carpeta actual, lo que abrió hace poco) y aplica las reglas de confianza del Paso 0.
