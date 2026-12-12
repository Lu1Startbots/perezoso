# Cómo se ve un buen requerimiento

## Características de un requerimiento bien escrito (ISO/IEC/IEEE 29148)
| Característica | Pregunta para revisarlo |
|---|---|
| Necesario | ¿Si lo quito, alguien lo extraña? |
| Inequívoco | ¿Dos personas lo entienden igual? |
| Verificable | ¿Se puede probar con un sí/no o un número? |
| Singular | ¿Pide una sola cosa? (sin "y", "y/o") |
| Completo | ¿Dice quién, qué, cuándo y con qué condición? |
| Factible | ¿Se puede hacer con el tiempo, dinero y tecnología disponibles? |
| Consistente | ¿No choca con otro requerimiento? |
| Trazable | ¿Tiene ID y se sabe de dónde salió? |
| Independiente de la implementación | ¿Dice el qué y no el cómo (salvo que sea una restricción real)? |

Para el conjunto: completo, consistente, factible, comprensible y validable con el cliente.

## Plantilla para reescribir
**[Actor/sistema] debe [acción] [objeto] [condición] [criterio medible].**
- Vago: "El sistema debe ser rápido al buscar productos."
- Claro: "El sistema debe mostrar los resultados de búsqueda de productos en menos de 2 segundos para el 95 % de las búsquedas, con hasta 500 usuarios simultáneos."

## Prioridad MoSCoW
- **Must** (debe): sin esto no hay producto o no se acepta.
- **Should** (debería): importante, pero hay alternativa temporal.
- **Could** (podría): deseable si hay tiempo.
- **Won't** (esta vez no): fuera de esta versión, explícitamente.

## No funcionales que casi siempre faltan (ISO/IEC 25010, en simple)
| Categoría | Pregunta típica |
|---|---|
| Rendimiento | ¿Cuántos usuarios a la vez? ¿Tiempo máximo de respuesta? |
| Disponibilidad | ¿Qué % del tiempo debe estar arriba? ¿Horario de soporte? |
| Seguridad | ¿Quién puede ver/editar qué? ¿Autenticación? ¿Cifrado? ¿Auditoría? |
| Privacidad | ¿Qué datos personales? ¿Consentimiento? ¿Cuánto tiempo se guardan? ¿Qué ley aplica? |
| Usabilidad y accesibilidad | ¿Dispositivos? ¿Idiomas? ¿Nivel WCAG? |
| Compatibilidad | ¿Navegadores, sistemas operativos, versiones mínimas? |
| Escalabilidad | ¿Crecimiento esperado en 1–3 años? |
| Mantenibilidad | ¿Quién lo mantiene después? ¿Documentación? ¿Código fuente para quién? |
| Respaldo y recuperación | ¿Cada cuánto se respalda? ¿Cuánto dato se puede perder (RPO) y en cuánto se recupera (RTO)? |
| Legal y normativo | ¿Factura electrónica, protección de datos, normas del sector (salud, finanzas)? |

## Señales de un documento en problemas
- Muchas palabras vagas (ver detector) y casi ningún número.
- Requerimientos sin actor ("se notificará…") o sin criterio de aceptación.
- "Igual que el sistema actual" sin describir el sistema actual.
- Anexos citados que no vienen.
- Fechas de entrega sin fechas para lo que debe entregar el cliente.
- Nadie definido para aprobar o aceptar.
