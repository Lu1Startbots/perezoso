# Modo escuchar (te lo lee en voz alta)

1. **Escribe un guion para el oído**, no para la vista: 2–4 minutos (~300–550 palabras).
   - Sin tablas, viñetas, emojis, markdown, URLs ni siglas raras (explícalas la primera vez: "RNF, o sea, requisitos no funcionales").
   - Frases cortas. Números como se dicen: "dos semanas", "tres millones de colones", "el quince de marzo".
   - Estructura: de qué trata → lo imprescindible → fechas y dinero → lo que está flojo o falta → qué hacer ahora.
   - Tono de colega que te lo cuenta en el carro. Cierra con: "Eso es todo. Si quieres el detalle, pídeme el informe o las preguntas para el cliente."
2. **Guárdalo** con Write en `~/.perezoso/textos/<doc>-audio.txt` (esa carpeta no pide permiso).
3. **Conviértelo en audio** con la voz que el usuario eligió, y deja el audio junto al documento para que lo encuentre:
   `PY "S/hablar.py" "~/.perezoso/textos/<doc>-audio.txt" --guardar "<carpeta del documento>/<doc> (audio)"`
   (escribe `~` ya expandido a la carpeta de usuario real; sin extensión en `--guardar`, el script pone .wav, .mp3 o .aiff según el motor).
   - Este paso pide permiso: según la voz, el guion puede ir a internet. Dile en una línea qué voz usará.
   - Usa la voz guardada como preferencia (motor sistema, edge, piper, servidor o comando). Si no hay, usa Piper si tiene una voz bajada o, si no, la voz del sistema.
   - Abre el audio en el reproductor, para pausar y adelantar.
   - Opciones: `--motor`, `--voz`, `--velocidad -3…3`, `--no-abrir`, `--guardar RUTA`, `--directo` (solo voz del sistema, habla ya).
   - Si el usuario pide "otra voz", "una voz más natural" o "la de VoiceStudio", sigue el flujo del comando `/perezoso:voz` (catálogo → probar → guardar preferencia). Con el plugin puede escribir `/perezoso:voz`.
   - Si el motor elegido falla, el script cae a la voz del sistema y avisa por qué. Si avisa que no hay voz en español, pásale al usuario el paso para instalarla (el script lo imprime).
4. **Sin voz disponible** (claude.ai en la web, app móvil, Cowork en la nube, servidor sin audio): entrega el guion y sugiere el lector del teléfono o del navegador (Android: "Seleccionar para pronunciar"; iPhone: Ajustes → Accesibilidad → Contenido leído; Edge: "Leer en voz alta").
