# Modo proyecto (explícame mi proyecto entero)

Para "explícame mi proyecto", "léete todo y dime en qué estamos", "¿de qué va esta carpeta/repositorio?", o cuando el usuario apunta a una carpeta en vez de un archivo. Por defecto: la carpeta actual.

## 1. Inventario rápido (no leas a ciegas)
- Mira la estructura (2–3 niveles), ignorando `node_modules`, `.git`, `dist`, `build`, `vendor`, `venv`, cachés y binarios.
- ¿Es una carpeta de **documentos** (PDF, Word, Excel…)? → `PY "S/extraer_texto.py" CARPETA` y lee todo lo que devuelva.
- ¿Es un proyecto de **software**? Lee, en este orden:
  1. `README*`, `docs/`, los `.md` de la raíz y cualquier documento de requerimientos o diseño (léelos completos: son el "qué").
  2. Manifiestos: `package.json`, `pyproject.toml`, `requirements.txt`, `pom.xml`, `build.gradle`, `composer.json`, `Gemfile`, `go.mod`, `Cargo.toml`, `*.csproj`, `pubspec.yaml`.
  3. Cómo se despliega: `Dockerfile`, `docker-compose*`, `vercel.json`, `netlify.toml`, `.github/workflows/`, `Jenkinsfile`, infraestructura.
  4. Datos: migraciones, `schema.prisma`, `*.sql`, modelos/entidades.
  5. Entradas y rutas: `main`/`index`/`app`, rutas o endpoints, pantallas principales.
  6. `.env.example` (nunca abras `.env` reales ni archivos de llaves).
  7. Pendientes: busca `TODO`, `FIXME`, `HACK`; `CHANGELOG`; si hay git, `git log --oneline -20` para saber en qué se ha trabajado últimamente.
- Proyectos grandes: delega en el agente `auditor-requerimientos` (si existe) o avanza por áreas tomando notas.

## 2. Entrega

## 🦥 Tu proyecto en 1 minuto
Qué es · para quién · en qué estado está (idea / en construcción / en producción) · lo más importante que falta.

## Cómo está armado
Tecnologías (con versión si aparece) y las partes principales: `carpeta/` → para qué sirve. Si ayuda, un diagrama simple (texto o mermaid) de cómo fluye la información.

## Qué hace hoy
Funcionalidades que existen, con dónde están (`archivo:línea` o documento y página).

## Qué falta o está a medias
- TODOs y partes incompletas.
- Si hay documento de requerimientos: matriz corta **requerimiento → ¿implementado? (✅/🟡/❌/❓) → evidencia**.
- Errores evidentes que viste al leer (sin ejecutar nada).

## Cómo correrlo
Pasos según README y scripts. Si no está documentado, dilo.

## Riesgos y deuda técnica (top 5)

## Si yo fuera tú, haría esto ahora
Tres pasos concretos.

## Reglas
- No ejecutes, instales ni modifiques nada para "probar" sin permiso del usuario: este modo es de lectura.
- Nunca muestres secretos (contraseñas, llaves, tokens, cadenas de conexión) aunque los veas en un archivo.
- Cita `archivo:línea` para que pueda ir directo.
