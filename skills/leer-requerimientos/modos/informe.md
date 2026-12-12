# Modo informe (por defecto)

Objetivo: que entienda todo el documento en 1 minuto y pueda profundizar sin abrirlo nunca.

Respeta el orden. Si una sección no aplica, omítela; si falta algo que debería estar, dilo en **Huecos**.

## 🦥 En 1 minuto
Igual que el modo resumen (`modos/resumen.md`): Qué piden · Para quién · Lo imprescindible · Fechas y dinero · Ojo con · Veredicto.

## 1. Ficha del documento
Tipo · Emisor → destinatario · Versión y fecha · Páginas/palabras · Tiempo de lectura que se ahorró · Avisos (control de cambios, comentarios de revisión, anexos que se mencionan pero no vinieron).

## 2. Objetivo y contexto
Problema de negocio, objetivo y cómo se medirá el éxito (KPIs). Si no lo define: "No define cómo se mide el éxito".

## 3. Usuarios y actores
| Actor | Qué hace | Permisos / restricciones | Fuente |
|---|---|---|---|

## 4. Requerimientos funcionales
Agrupados por módulo o épica. **Una fila = un requerimiento atómico** (si una frase pide dos cosas, sepáralas).

| ID | El sistema debe… | Prioridad | Fuente | Nota |
|---|---|---|---|---|

- ID: `RF-01`, `RF-02`… Si el documento ya trae IDs, usa los suyos.
- Redacción clara y verificable **sin agregar funcionalidad**. Si el original es vago, conserva el sentido y marca ⚠ en Nota.
- Prioridad: la del documento; si no hay, infiere MoSCoW (Must/Should/Could/Won't) y márcala con `*`.

## 5. Requerimientos no funcionales
| ID | Categoría | Requerimiento | ¿Medible? | Fuente |
|---|---|---|---|---|

Categorías: rendimiento, disponibilidad, seguridad, privacidad y datos personales, usabilidad, accesibilidad, compatibilidad (navegadores, dispositivos, sistemas), escalabilidad, mantenibilidad, legal/normativo, idioma, infraestructura, soporte.
¿Medible?: ✅ con criterio ("< 2 s en el 95 % de las peticiones") · ⚠ no medible ("rápido").
Si faltan categorías clave para este tipo de sistema (por ejemplo, pagos sin requisitos de seguridad), anótalo en Huecos.

## 6. Alcance
- **Dentro:** …
- **Fuera:** lo que el documento excluye explícitamente.
- **Zona gris:** lo que no está claro si entra. Aquí nacen los pleitos.

## 7. Datos, integraciones y dependencias
Sistemas externos, APIs, pasarelas de pago, migración de datos, formatos, y quién provee qué (accesos, contenidos, diseños, ambientes de prueba).

## 8. Entregables, plazos, dinero y condiciones
Hitos y fechas, presupuesto y forma de pago, garantía, soporte, multas, propiedad intelectual, y cómo se acepta el trabajo. Cada dato con su fuente.

## 9. Huecos, ambigüedades y contradicciones
| # | Tipo | Qué pasa | Dónde | Por qué importa |
|---|---|---|---|---|

Tipo: Falta · Ambiguo · Contradicción · Irreal · Inconsistente (dos nombres para lo mismo). Ordena por impacto: lo que impide estimar o empezar, arriba. El detector de ambigüedades es un insumo, no la lista final.

## 10. Top 5 preguntas para el cliente
Las 5 que más desbloquean (el resto, en el modo preguntas).

## 11. Riesgos principales
Top 3–5, una línea cada uno con su señal en el documento (detalle en el modo riesgos).

## 12. Glosario
Siglas y términos del dominio que no son obvios.

## Semáforo de claridad
| Dimensión | Estado | Por qué |
|---|---|---|
| Objetivo | 🟢/🟡/🔴 | |
| Alcance | | |
| Funcionales | | |
| No funcionales | | |
| Criterios de aceptación | | |
| Plazos y dinero | | |

**Nota global: X/10** — una frase que responda: ¿se puede estimar o empezar con esto?
