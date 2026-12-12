# Cómo contribuir a Perezoso 🦥

¡Gracias por querer ayudar! Perezoso es de la comunidad: cualquiera puede proponer mejoras, reportar errores o agregar funciones.

*Contributions in English are welcome too.*

## Pruébalo en tu compu en 1 minuto

```bash
git clone https://github.com/Lu1Startbots/perezoso
cd perezoso
claude --plugin-dir .
```

Dentro de Claude Code escribe `/perezoso:leer soda` para usar el documento de ejemplo. Cada cambio que hagas en los archivos se prueba igual: cierra y vuelve a abrir Claude Code con `--plugin-dir .`.

Antes de mandar tu cambio, revisa que el plugin siga siendo válido:

```bash
claude plugin validate . --strict
```

## Dónde va cada cosa

| Quiero… | Toca esto |
|---|---|
| Un modo nuevo (por ejemplo, "propuesta comercial") | `skills/leer-requerimientos/modos/<modo>.md`, un comando en `skills/<modo>/SKILL.md`, la tabla del Paso 4 en `skills/leer-requerimientos/SKILL.md`, `skills/ayuda/SKILL.md` y el `README.md` |
| Detectar más frases ambiguas | `skills/leer-requerimientos/scripts/detectar_ambiguedades.py` |
| Leer un formato nuevo | `skills/leer-requerimientos/scripts/extraer_texto.py` |
| Encontrar mejor los documentos | `skills/leer-requerimientos/scripts/buscar_documento.py` |
| Un motor de voz nuevo | `skills/leer-requerimientos/scripts/hablar.py` (diccionario `MOTORES`) y `skills/voz/SKILL.md` |
| Mejorar la página | `docs/index.html` (tiene español e inglés: cambia los dos) |

## Reglas de la casa

- **Solo Python estándar** (3.8+) en los scripts. Si algo necesita una librería, que sea opcional: impórtala dentro de un `try` y explica cómo instalarla.
- **Nada de datos reales.** No subas documentos de clientes, contraseñas, claves ni datos personales. Usa ejemplos ficticios como el de la soda.
- **Los scripts no se conectan a internet**, salvo los motores de voz que el usuario elige a propósito (y que avisan).
- **Nada se envía ni se crea sin preguntar**: correos, tickets o archivos fuera de la carpeta del usuario siempre piden confirmación.
- **Cero inventos**: todo lo que Perezoso afirma debe poder citarse al documento.
- Textos en español neutro, cercanos y cortos.

## Cómo mandar tu cambio

1. Haz un fork y crea una rama.
2. Un cambio por pull request, con una explicación corta de qué cambia y cómo lo probaste.
3. Si agregas un comando o un modo, actualiza el `README.md`, `skills/ayuda/SKILL.md` y el `CHANGELOG.md`.

La rama `main` está protegida: nadie puede borrarla ni reescribir su historia, y los cambios entran por pull request. Tu pull request tiene que pasar la revisión automática **Validar**, que compila los scripts en Linux, Mac y Windows (desde Python 3.8), los prueba con el documento de ejemplo y valida el plugin. Después lo aprueba un mantenedor. Al participar aceptas el [código de conducta](CODE_OF_CONDUCT.md). Los problemas de seguridad se reportan en privado: lee [SECURITY.md](SECURITY.md).

## Publicar una versión (mantenedores)

1. Sube `version` en `.claude-plugin/plugin.json` y anota los cambios en `CHANGELOG.md`.
2. Crea un release `vX.Y.Z` en GitHub. La acción `Empaquetar skill` adjunta sola `perezoso-skill.zip` para quienes usan claude.ai en el navegador.
3. Quienes ya lo tienen instalado lo actualizan con `claude plugin marketplace update perezoso` y `claude plugin update perezoso@perezoso`, o desde el menú `/plugin`.

## ¿Dudas o ideas?

Abre un [issue](https://github.com/Lu1Startbots/perezoso/issues/new/choose). No hay preguntas tontas.
