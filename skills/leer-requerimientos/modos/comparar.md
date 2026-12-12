# Modo comparar versiones

Cuando hay dos versiones ("v1 y v2", "el nuevo que mandaron", "¿qué cambió?").

1. Encuentra ambas (Paso 0 de la skill: el buscador suele listar las dos versiones juntas). Si no está claro cuál es la vieja, usa la fecha de modificación y dilo.
2. Corre `PY "S/comparar_versiones.py" "VIEJO" "NUEVO"` (cualquier formato soportado). Da estadísticas y los párrafos nuevos, eliminados y modificados, con diff por palabra (`[-borrado-]{+agregado+}`) y ⚠ en los cambios que tocan números, fechas, dinero u obligatoriedad. Si el reporte es largo, léelo completo desde el archivo que indica.
3. Si alguno es un PDF que el script no puede leer, lee ambos con Read y compáralos sección por sección.
4. **Interpreta, no copies el diff:**

**🦥 Qué cambió en 1 minuto** (3–6 viñetas)

### ⚠ Cambios que mueven alcance, plazo o dinero
| Cambio | Antes | Ahora | Impacto | Fuente (v1 → v2) |
|---|---|---|---|---|

### ➕ Nuevo · ➖ Eliminado · ✏️ Modificado
Agrupado por sección, una línea por cambio.

### 🕵️ Cambios silenciosos
Detalles de redacción con efecto grande: "debería" → "debe", "opcional" → obligatorio, "hasta 100" → "ilimitado", un "no" que aparece o desaparece, plazos que se acortan, responsables que cambian.

### Preguntas que abre la nueva versión
Si el cambio afecta una estimación o cotización ya enviada, dilo explícitamente.
