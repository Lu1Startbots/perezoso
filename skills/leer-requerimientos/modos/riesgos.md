# Modo riesgos (red flags)

| # | Riesgo | Tipo | Prob. | Impacto | Señal en el documento | Cómo cubrirse |
|---|---|---|---|---|---|---|

Tipo: Alcance · Técnico · Plazo · Dinero/contrato · Legal/datos · Terceros · Operación/soporte · Adopción.
Probabilidad e impacto: Alta / Media / Baja. Ordena por probabilidad × impacto.

## Señales clásicas que debes buscar
- **Alcance abierto:** "etc.", "entre otros", "todo tipo de", "cualquier", "según sea necesario", "reportes varios", "y demás funcionalidades".
- **Precio fijo con alcance ambiguo**, o cambios sin un proceso de control de cambios.
- **Aceptación subjetiva:** "a satisfacción del cliente", "que se vea bien", sin criterios ni plazo de revisión.
- **Plazos sin dependencias:** fechas fijas que dependen de que el cliente entregue contenidos, accesos o APIs, sin fecha para esas entregas.
- **Integraciones a ciegas:** "integrar con el sistema actual" sin documentación, API ni ambiente de pruebas.
- **Migración de datos** sin volumen, calidad ni formato.
- **Datos sensibles** (salud, finanzas, menores, biometría, ubicación): exigen cumplir la ley de protección de datos del país, consentimiento, cifrado y política de retención.
- **Pagos, facturación e impuestos:** normativa local (factura electrónica) y PCI-DSS si se tocan tarjetas.
- **Disponibilidad exigente** (99,9 %+, 24/7) sin presupuesto de infraestructura ni guardias.
- **Soporte o garantía ilimitados**, multas y penalizaciones, propiedad intelectual total que incluya tus herramientas propias.
- **Contradicciones** ("funciona sin internet" + "pagos en tiempo real"; "fase 1 incluye todo" + "entrega en 4 semanas").
- **Dependencia de una sola persona** ("lo que defina el gerente") o de un único proveedor.

## Cierre
**Las 3 cosas que yo negociaría antes de firmar** (concretas, con la redacción sugerida).
Aclara en una línea que no es asesoría legal: las cláusulas de un contrato las debe revisar un abogado.
