# Perezoso 🦥 — Claude lee por ti

> **¿Te da pereza leer?** Conecta este plugin y Claude te lee tus documentos de requerimientos (o tu proyecto entero) y te los explica. Tú no lees ni una línea.

Un regalo de **Starbots** para la comunidad. Gratis, de código abierto (MIT) y **con tu misma suscripción de Claude**: sin API keys, sin cuentas nuevas, sin pagar nada extra.

🌐 Página del proyecto (español e inglés): https://lu1startbots.github.io/perezoso/ · 🇺🇸 [Read in English](README.en.md)

---

## ¿Qué hace?

1. **Encuentra el documento solo.** No escribes rutas: copias el archivo, dices cómo se llama más o menos, o de qué trata, y Perezoso lo busca.
2. **Lo lee completo.** PDF, Word, Excel, PowerPoint, LibreOffice, Markdown, HTML, RTF, TXT, CSV. Con tablas, numeración, comentarios de revisión, notas al pie y control de cambios.
3. **Te lo explica en 1 minuto** y, si quieres más, te da:

| Pídele | Y te da |
|---|---|
| `/perezoso:leer` | Resumen de 1 minuto + informe completo: requerimientos numerados **con la página de donde salen**, alcance, plazos, dinero, huecos, contradicciones y semáforo de claridad |
| `/perezoso:proyecto` | **Tu proyecto o carpeta entera explicada**: qué es, cómo está armado, qué hace, qué falta y qué harías ahora |
| `/perezoso:resumen` | Solo lo esencial |
| `/perezoso:preguntas` | Preguntas para el cliente, listas para mandar por correo o WhatsApp |
| `/perezoso:historias` | Historias de usuario con criterios de aceptación (Gherkin) |
| `/perezoso:riesgos` | Red flags y qué negociar antes de firmar |
| `/perezoso:estimar` | Estimación orientativa de horas y plazo (y costo con tu tarifa) |
| `/perezoso:comparar` | Qué cambió entre la versión vieja y la nueva (y los cambios "silenciosos") |
| `/perezoso:backlog` | CSV para Jira, Linear, Azure DevOps, Notion… o script para GitHub Issues |
| `/perezoso:escuchar` | **Te lo lee en voz alta**: guion de 3 minutos convertido en audio con la voz que elijas |
| `/perezoso:voz` | **Elige tu voz**: la de tu compu, voces neuronales de Edge, Piper local, tu servidor (VoiceStudio, Kokoro…) o cualquier repo de voz de GitHub |
| `/perezoso:explicar` | Explicado fácil: como a un niño, para tu jefe, para el equipo técnico o para diseño |
| `/perezoso:checklist` | Qué entregar o cumplir en una licitación, o matriz de "¿mi propuesta cumple?" |
| `/perezoso:copiado` | Lee lo que copiaste (un archivo o un texto de un correo o página) |
| `/perezoso:ayuda` | Este menú |

Y sin comandos también: escribe *"me da pereza leer el pliego que bajé ayer, explícamelo"* y Perezoso se activa solo.

---

## Cómo le indicas el documento (sin escribir rutas)

| Forma | Cómo |
|---|---|
| 📋 **Copiar y listo** (la más rápida) | Selecciona el archivo en el Explorador o Finder → **Ctrl+C** (Cmd+C) → escribe `/perezoso:leer` |
| 🗣 **Por nombre aproximado** | `/perezoso:leer clinica` — no importan tildes, mayúsculas ni guiones; elige solo la versión más nueva (v1, v2, final…) |
| 🔎 **Por tema** | `/perezoso:leer el de los motorizados` — si el nombre no coincide, busca **dentro** de los documentos |
| 🕘 **Lo último que abriste** | `/perezoso:leer` sin nada — propone lo que abriste o bajaste hace poco |
| 🖱 **Arrastrar o @** | Arrastra el archivo al chat o escribe `@` y elige el archivo |
| 📁 **Todo el proyecto** | `/perezoso:proyecto` en la carpeta del proyecto |

Busca en: lo que copiaste, la carpeta actual, tus documentos recientes, Descargas, Escritorio, Documentos, OneDrive e iCloud Drive. Todo pasa en tu computadora.

---

## Voces: elige con quién quieres que te lo lean

Escribe `/perezoso:voz`: te muestra las opciones, te deja oír una muestra de cada una y guarda la que te guste.

| Motor | Calidad | Dónde corre | Qué necesitas |
|---|---|---|---|
| **sistema** | Básica | Tu compu, sin internet | Nada (si suena en inglés, instala la voz en español del sistema) |
| **edge** | Muy natural (María y Juan de Costa Rica, Dalia de México, Elena de Argentina…) | Servicio en línea de Microsoft: el guion viaja a ellos | `pip install edge-tts` |
| **piper** | Neuronal, buena | Tu compu, sin internet | `pip install piper-tts` + bajar una voz (~60 MB) |
| **servidor** | La que tengas: hasta tu propia voz clonada | Tu servidor de voz: [VoiceStudio](https://github.com/debpalash/VoiceStudio), Kokoro-FastAPI, LocalAI… | La URL y la voz (API estilo OpenAI `/v1/audio/speech`) |
| **comando** | La de cualquier repo de voz de GitHub | Donde lo instales | Una plantilla: `"mi-tts --file {entrada} --out {salida} --voice {voz}"` |

También desde la terminal:
```bash
python hablar.py --catalogo
python hablar.py --probar --motor edge --voz es-CR-MariaNeural
python hablar.py --motor edge --voz es-CR-MariaNeural --guardar-preferencia
python hablar.py --motor servidor --url http://127.0.0.1:3900 --voz mi-voz --guardar-preferencia
```
La preferencia queda en `~/.perezoso/voz.json`. Las claves de servidores nunca se guardan ahí: van en una variable de entorno (por defecto `PEREZOSO_TTS_KEY`). Si el motor elegido falla, Perezoso usa la voz del sistema para que igual lo escuches.

---

## Instalación (2 minutos)

### Claude Code (terminal o pestaña Code de la app de escritorio)
Dentro de Claude Code escribe:
```
/plugin marketplace add Lu1Startbots/perezoso
/plugin install perezoso@perezoso
```
O desde la terminal:
```bash
claude plugin marketplace add Lu1Startbots/perezoso
claude plugin install perezoso@perezoso
```
En la app de escritorio también puedes usar el botón **+** junto al cuadro de texto → **Plugins** → agregar el marketplace `Lu1Startbots/perezoso`.

### Cowork y chat de la app de Claude
**Personalizar → Plugins → Agregar → Agregar marketplace** → escribe `Lu1Startbots/perezoso` → instala **perezoso**.

### claude.ai en el navegador (solo la skill)
1. Descarga `perezoso-skill.zip` de [la última versión](https://github.com/Lu1Startbots/perezoso/releases/latest).
2. **Personalizar → Skills → Agregar → Subir skill** y elige el zip.
3. Activa "ejecución de código y creación de archivos" en la configuración.
4. Adjunta tu documento y escribe "léemelo".

> En claude.ai web Perezoso no puede ver las carpetas de tu compu: ahí adjuntas el archivo. Los comandos `/perezoso:…` son del plugin (Claude Code y Cowork); en claude.ai pides lo mismo con palabras.

### Requisitos
- Una suscripción de Claude con Claude Code o Cowork (o claude.ai con skills).
- **Python 3.8+** para los scripts (en Mac y Linux ya viene; en Windows: `winget install Python.Python.3.12`). Solo usa la librería estándar.
- Opcional: `pypdf` mejora la lectura de PDF (`pip install pypdf`); sin él Claude lee el PDF directamente. LibreOffice convierte .doc/.xls/.ppt viejos.

---

## Pruébalo ya

En la carpeta [`ejemplos/`](ejemplos/) hay un documento de requerimientos ficticio (y lleno de trampas) de una app de pedidos para una soda, en dos versiones:

```
/perezoso:leer soda
/perezoso:comparar soda
/perezoso:preguntas soda
/perezoso:escuchar soda
```

---

## Privacidad

- Los scripts corren **en tu computadora**, solo con Python estándar, y **no se conectan a internet**.
- El texto que Claude lee viaja a Claude como cualquier conversación, bajo los términos de tu cuenta. No mandes documentos que tu contrato o tu empresa no te permitan compartir con una IA.
- Perezoso nunca envía correos, crea tickets ni sube archivos por su cuenta: solo los redacta y te pregunta.
- El buscador solo lee nombres y fechas de archivos (y el contenido cuando le pides buscar por tema).
- El texto que saca de tus documentos queda en `~/.perezoso/textos/` y se borra solo a los 7 días.
- Las voces **sistema** y **piper** son 100 % locales. **edge** manda el guion de audio a Microsoft; **servidor** lo manda al servidor que tú configures.

---

## Preguntas frecuentes

**¿Cuesta algo?** No. Usa tu suscripción de Claude. Sin API keys.

**¿Funciona con documentos en inglés?** Sí. Te responde en tu idioma.

**¿Y si el PDF es escaneado?** Claude mira las páginas como imágenes.

**¿Y documentos de 300 páginas?** Sí: el texto se guarda en `~/.perezoso/textos/` y Claude lo lee completo por partes. Para varios documentos enormes usa un agente aparte (`auditor-requerimientos`) para no llenar tu conversación.

**¿Inventa cosas?** Está instruido para citar la página o sección de todo lo que dice, escribir "No lo dice" cuando algo falta y marcar sus deducciones como supuestos. Igual, para decisiones importantes revisa las citas.

**La voz suena robótica o en inglés.** Usa `/perezoso:voz` y elige Edge, Piper o tu servidor. Para mejorar la voz del sistema, instala una en español: Windows → Configuración → Hora e idioma → Voz → Agregar voces. Mac → Ajustes → Accesibilidad → Contenido leído.

**¿Cómo lo actualizo?** En la terminal: `claude plugin marketplace update perezoso` y luego `claude plugin update perezoso@perezoso`. También desde el menú `/plugin` → Marketplaces → perezoso. Después abre una sesión nueva de Claude Code.

**¿Me va a pedir permiso a cada rato?** No. Mientras usas un comando de Perezoso, Claude usa sin preguntarte solo lo del propio plugin: sus instrucciones, sus 4 scripts de lectura (buscar, extraer, revisar y comparar) y su carpeta `~/.perezoso/textos/`. Crear el audio, instalar una voz o abrir directamente un PDF escaneado fuera de tu carpeta sí te pide permiso.

---

## Estructura

```
perezoso/
├── .claude-plugin/
│   ├── plugin.json            # el plugin
│   └── marketplace.json       # este repo es su propio marketplace
├── skills/
│   ├── leer-requerimientos/   # el cerebro (se activa solo)
│   │   ├── SKILL.md
│   │   ├── modos/             # informe, resumen, proyecto, preguntas, historias, riesgos…
│   │   ├── referencias/       # cómo se ve un buen requerimiento
│   │   └── scripts/           # buscar_documento, extraer_texto, detectar_ambiguedades,
│   │                          # comparar_versiones, hablar
│   └── leer/ resumen/ proyecto/ preguntas/ …   # los comandos /perezoso:…
├── agents/auditor-requerimientos.md
├── ejemplos/                  # documento demo v1 y v2
├── docs/                      # la página del proyecto (GitHub Pages)
└── .github/                   # plantillas de issues y PR, y la acción que arma el zip
```

## Contribuir
Issues y pull requests bienvenidos: más formatos, más modos, mejores palabras para el detector de ambigüedades, traducciones. Todo está en [CONTRIBUTING.md](CONTRIBUTING.md). Para probar tus cambios: `claude --plugin-dir .`

## Licencia
[MIT](LICENSE) — úsalo, cámbialo y compártelo.

Hecho con 🦥 por la comunidad de Starbots.
