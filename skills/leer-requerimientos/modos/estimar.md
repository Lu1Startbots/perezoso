# Modo estimación (orientativa)

Empieza siempre con: *"Estimación orientativa basada solo en el documento; no es una cotización."*

1. **Descompón** en paquetes de trabajo por módulo (desde los RF/RNF) y agrega el trabajo que nadie escribe: descubrimiento y diseño UX, arquitectura e infraestructura, integraciones, migración, QA, despliegue, documentación y capacitación, gestión.
2. **Tres puntos por paquete**, en horas: optimista (O), probable (P), pesimista (Pe). PERT = (O + 4P + Pe) / 6.

| Paquete | Incluye | O | P | Pe | PERT | Supuestos |
|---|---|---|---|---|---|---|

3. **Suma** y agrega gestión + QA si no las desglosaste (~15–25 %) y **contingencia por ambigüedad**: 10 % si el semáforo es casi todo 🟢, 20–30 % si hay 🟡, 40 % o más si hay 🔴 en alcance o criterios de aceptación.
4. **Calendario:** usa el tamaño de equipo y horas por semana que diga el usuario. Si no hay datos, muestra el ejemplo con 1 y con 3 personas a 30 h productivas por semana.
5. **Costo:** solo si el usuario da su tarifa (por hora o por rol). Nunca inventes tarifas. Sin tarifa → deja la fórmula `horas × tarifa`.
6. **Supuestos** que tomaste y **qué haría subir o bajar** la estimación (enlazado a las preguntas bloqueantes).
7. **¿Cabe?** Compara con el plazo y el presupuesto del documento. Si no cabe, propone un recorte por MoSCoW: qué entra en una v1.

Rangos honestos: mejor "180–260 h" que un número con precisión falsa.
