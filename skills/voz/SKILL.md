---
name: voz
description: 🦥 Elige la voz con la que Perezoso te lee — la de tu compu, voces neuronales de Edge, Piper local, tu servidor de voz (VoiceStudio, Kokoro…) o cualquier repo de voz de GitHub — pruébala y guárdala
argument-hint: "[opcional: motor o voz, ej. 'edge, María de Costa Rica']"
disable-model-invocation: true
allowed-tools: Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*") Bash(python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*" *) Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*") Bash(python3 "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/*" *)
---

Ayuda al usuario a elegir, probar y guardar la voz de Perezoso 🦥.
Script: `${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/hablar.py` (ejecútalo con `python3`, o `python` en Windows).

1. Corre `hablar.py --catalogo` y muéstrale, en corto, las opciones con su estado (✅ lista · ⬜ falta instalar):
   - **Sistema:** ya está, 100 % local, calidad básica.
   - **Edge:** la más natural, gratis y sin cuenta; necesita `pip install edge-tts`. El guion viaja a Microsoft para convertirse en audio: no la recomiendes para documentos confidenciales.
   - **Piper:** neuronal y local (sin internet después de bajar la voz), ~60 MB por voz; necesita `pip install piper-tts` y `hablar.py --descargar-voz NOMBRE`.
   - **Tu servidor:** VoiceStudio (github.com/debpalash/VoiceStudio, alternativa local a ElevenLabs con clonación de voz), Kokoro-FastAPI, LocalAI u otro que tenga API estilo OpenAI (`POST /v1/audio/speech`). Necesita la URL (VoiceStudio corre por defecto en `http://127.0.0.1:3900`) y el nombre de la voz que muestre su interfaz.
   - **Comando:** cualquier repo de voz de GitHub con línea de comandos, con una plantilla como `"mi-tts --file {entrada} --out {salida} --voice {voz}"`.
   Si el usuario ya dijo algo aquí: «$ARGUMENTS», úsalo para ir directo a esa opción.
2. Pregunta cuál quiere, con opciones para elegir. Para las voces usa las sugeridas del catálogo; con Edge puedes mostrar todas las de español con `hablar.py --listar-voces --motor edge`.
3. Si hay que instalar algo (`pip install …`) o bajar una voz (~60 MB), **pide permiso antes** diciendo qué se instala, de dónde y cuánto pesa. Sin un sí, no instales nada.
4. **Prueba:** `hablar.py --probar --motor M --voz V` (más `--url`, `--modelo`, `--clave-env` o `--comando` si aplica). Se abre el reproductor con una frase de muestra. Pregunta si le gusta; si no, ofrece otra (otra región, otro género, más lento con `--velocidad -1`).
5. **Guardar:** cuando le guste, `hablar.py --motor M --voz V [--velocidad N] [--url U] [--modelo X] [--clave-env VAR] [--comando "…"] --guardar-preferencia`. Desde ahí `/perezoso:escuchar` usa esa voz siempre.
6. **Claves:** nunca escribas una clave o token en archivos ni en el chat. Si el servidor pide clave, explícale que la ponga él en una variable de entorno (Windows: `setx PEREZOSO_TTS_KEY "su-clave"` y abrir una terminal nueva; Mac/Linux: `export PEREZOSO_TTS_KEY=su-clave` en su perfil) y guarda solo el nombre de la variable con `--clave-env PEREZOSO_TTS_KEY`.

Si el motor elegido falla al usarlo, el script cae solo a la voz del sistema para que igual lo escuche, y avisa qué falló.

**Sin pedir permiso a cada paso:** llama a los scripts con la ruta completa entre comillas, tal cual: `python "${CLAUDE_PLUGIN_ROOT}/skills/leer-requerimientos/scripts/NOMBRE.py" …` (`python3` en Mac/Linux). Así quedan aprobados de antemano.
