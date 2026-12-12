# Modo historias de usuario

1. Agrupa en **épicas** (módulos o grandes objetivos).
2. Por cada requerimiento funcional (y los no funcionales que afectan un flujo), escribe:

**HU-<n> · Título corto**
Como <rol concreto del documento>, quiero <acción>, para <beneficio>.
- Fuente: RF-xx (cita) · Prioridad: MoSCoW · Tamaño: XS / S / M / L / XL
- Criterios de aceptación:

```gherkin
Escenario: <camino feliz>
  Dado <contexto>
  Cuando <acción>
  Entonces <resultado verificable>

Escenario: <error o caso borde>
  Dado ...
  Cuando ...
  Entonces ...
```
- Dudas: lo que falta para cerrarla (enlaza con el modo preguntas).

## Reglas
- **INVEST:** independiente, negociable, valiosa, estimable, pequeña (si es XL, pártela) y testeable.
- Al menos un escenario negativo o caso borde por historia con lógica (validaciones, permisos, pagos, límites).
- **No inventes reglas de negocio.** Si un criterio depende de un dato que no está, escríbelo con `<?>` y deja la duda anotada. Marca como "(inferida)" las historias que el documento no pide explícitamente.
- Palabras clave en el idioma del usuario: Dado / Cuando / Entonces / Y / Pero (o Given / When / Then). Si usan Cucumber o Behave en español, el archivo `.feature` necesita `# language: es` en la primera línea.

## Cierre
Tabla mapa: Épica → historias → cantidad por tamaño.
Si son más de ~15 historias, guárdalas en `<doc>.perezoso-historias.md` (o `.feature`) y en el chat muestra solo el mapa y 3 ejemplos.
