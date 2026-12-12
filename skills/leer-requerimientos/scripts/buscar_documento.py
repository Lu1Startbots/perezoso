#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Perezoso 🦥 · buscar_documento.py
Encuentra el documento que quieres que Claude te lea, sin que escribas rutas.

Uso:
  python buscar_documento.py [PISTA ...] [--donde CARPETA] [--max 8] [--contenido] [--json]
  python buscar_documento.py --portapapeles-texto      (guarda el texto copiado para leerlo)

Ejemplos de PISTA: "clinica", "el pliego de la muni", "cotización v3", "lo que bajé ayer"
Sin pista: propone lo que copiaste o lo más reciente que suene a requerimientos.

Dónde busca, en este orden:
  1. Lo que copiaste: archivos copiados (Ctrl+C en el Explorador / Cmd+C en Finder)
     o una ruta en el portapapeles.
  2. Una ruta escrita en la pista (aunque traiga comillas o file://).
  3. La carpeta actual (el proyecto abierto).
  4. Tus documentos abiertos recientemente (Windows, Mac y Linux).
  5. Descargas, Escritorio, Documentos, OneDrive e iCloud Drive.

Cómo ordena: parecido del nombre con la pista (sin importar tildes, mayúsculas ni
guiones), si el nombre suena a requerimientos (PRD, SRS, RFP, pliego, alcance…),
qué tan reciente es y de dónde salió. Si el nombre no coincide, mira DENTRO de
los documentos más recientes buscando las palabras de la pista.

Solo lee nombres y fechas (y contenido cuando hace falta). No sube nada a internet.
Imprime MEJOR=<ruta> y CONFIANZA=alta|media|baja para que Claude decida si
preguntar o leer directo.
"""
from __future__ import annotations

import argparse
import base64
import difflib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from datetime import datetime
from urllib.parse import unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extraer_texto import SOPORTADOS, extraer, utf8_stdout  # noqa: E402

DOC_FUERTES = {".pdf", ".docx", ".docm", ".doc", ".odt", ".rtf", ".pptx", ".ppt", ".odp", ".xlsx", ".xlsm", ".xls", ".ods"}
DOC_TEXTO = {".md", ".markdown", ".txt", ".html", ".htm", ".csv", ".feature", ".rst", ".adoc"}
EXTENSIONES = (DOC_FUERTES | DOC_TEXTO) & (SOPORTADOS | {".doc", ".xls", ".ppt"})

IGNORAR_DIRS = {
    "node_modules", ".git", ".svn", ".hg", "venv", ".venv", "env", "__pycache__", "site-packages", "dist",
    "build", "target", "out", ".next", ".nuxt", "vendor", "bower_components", ".gradle", ".idea", ".vscode",
    "appdata", "library", "$recycle.bin", "program files", "program files (x86)", "windows", "programdata",
    "coverage", ".cache", ".terraform", "pods", "deriveddata", "cache", "caches", "logs", "tmp", "temp",
}
RUIDO_NOMBRE = re.compile(r"^(license|licencia|changelog|code_of_conduct|contributing|security|third.?party|notice)\b", re.I)

PALABRAS_REQ = [
    "requerimiento", "requerimientos", "requisito", "requisitos", "especificacion", "especificaciones",
    "spec", "specs", "srs", "prd", "brd", "frd", "rfp", "rfq", "rfi", "alcance", "pliego", "cartel",
    "licitacion", "tdr", "terminos de referencia", "brief", "historias", "historia de usuario", "user stories",
    "casos de uso", "caso de uso", "funcional", "funcionales", "propuesta", "cotizacion", "sow",
    "statement of work", "requirements", "requirement", "scope", "backlog", "mvp", "proyecto", "project",
    "contrato", "anexo", "documento", "analisis", "diseno", "arquitectura", "kickoff", "minuta", "acta",
    "readme", "manual", "guia", "plan", "roadmap", "producto",
]
VACIAS = {
    "el", "la", "los", "las", "de", "del", "que", "mi", "mis", "me", "un", "una", "unos", "unas", "por", "favor",
    "para", "con", "en", "y", "o", "a", "al", "lo", "le", "se", "su", "sus", "ese", "esa", "este", "esta",
    "documento", "documentos", "archivo", "archivos", "doc", "docs", "file", "lee", "leeme", "leelo", "lea",
    "leer", "abre", "abrir", "busca", "buscar", "encuentra", "the", "of", "my", "please", "read", "pdf", "word",
    "excel", "powerpoint", "dame", "quiero", "necesito", "sobre", "acerca", "habla", "trata", "nuevo", "ultimo",
    "ultima", "reciente", "bajado", "baje", "descargue", "descargado", "ayer", "hoy", "semana", "pasada",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[\s_\-.,()\[\]{}+]+", " ", s).strip()


# ───────────── portapapeles ─────────────

def _ps(script: str, timeout: int = 15) -> str:
    exe = shutil.which("powershell") or shutil.which("powershell.exe")
    if not exe:
        return ""
    cod = base64.b64encode(("[Console]::OutputEncoding=[System.Text.Encoding]::UTF8\n" + script).encode("utf-16-le")).decode()
    try:
        r = subprocess.run([exe, "-NoProfile", "-NonInteractive", "-STA", "-EncodedCommand", cod],
                           capture_output=True, timeout=timeout)
        return r.stdout.decode("utf-8", "replace")
    except Exception:
        return ""


_CACHE_PORTAPAPELES: tuple | None = None


def portapapeles() -> tuple[list, str]:
    """(rutas de archivos copiados, texto copiado). Se consulta una sola vez por ejecución."""
    global _CACHE_PORTAPAPELES
    if _CACHE_PORTAPAPELES is None:
        _CACHE_PORTAPAPELES = _leer_portapapeles()
    return _CACHE_PORTAPAPELES


def _leer_portapapeles() -> tuple[list, str]:
    sistema = platform.system()
    rutas, texto = [], ""
    try:
        if sistema == "Windows":
            salida = _ps(
                "try { Get-Clipboard -Format FileDropList -ErrorAction Stop | ForEach-Object { 'F|' + $_.FullName } } catch {}\n"
                "try { $t = Get-Clipboard -Raw -ErrorAction Stop; if ($t) { 'T|' + ($t -replace \"`r?`n\", ' \\n ') } } catch {}"
            )
            for linea in salida.splitlines():
                if linea.startswith("F|"):
                    rutas.append(linea[2:].strip())
                elif linea.startswith("T|"):
                    texto = linea[2:].replace(" \\n ", "\n")
        elif sistema == "Darwin":
            r = subprocess.run(["osascript", "-e", "try", "-e", "POSIX path of (the clipboard as «class furl»)",
                                "-e", "end try"], capture_output=True, text=True, timeout=10)
            if r.stdout.strip():
                rutas.append(r.stdout.strip())
            texto = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=10).stdout
        else:
            for cmd in (["wl-paste", "-n", "-t", "text/uri-list"], ["xclip", "-selection", "clipboard", "-o", "-t", "text/uri-list"]):
                if shutil.which(cmd[0]):
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    rutas += [unquote(urlparse(u).path) for u in r.stdout.split() if u.startswith("file://")]
                    break
            for cmd in (["wl-paste", "-n"], ["xclip", "-selection", "clipboard", "-o"]):
                if shutil.which(cmd[0]):
                    texto = subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
                    break
    except Exception:
        pass
    t = texto.strip().strip('"').strip("'")
    if t and len(t) < 500 and "\n" not in t:
        posible = unquote(urlparse(t).path) if t.startswith("file://") else t
        if os.path.isfile(os.path.expanduser(posible)):
            rutas.append(os.path.expanduser(posible))
            texto = ""
    return [r for r in rutas if os.path.exists(r)], texto


# ───────────── documentos recientes del sistema ─────────────

def recientes() -> dict:
    """{ruta: timestamp de último uso}"""
    sistema = platform.system()
    res = {}
    try:
        if sistema == "Windows":
            salida = _ps(
                "$sh = New-Object -ComObject WScript.Shell\n"
                "Get-ChildItem \"$env:APPDATA\\Microsoft\\Windows\\Recent\" -Filter *.lnk -ErrorAction SilentlyContinue |"
                " Sort-Object LastWriteTime -Descending | Select-Object -First 250 | ForEach-Object {"
                " try { $t = $sh.CreateShortcut($_.FullName).TargetPath; if ($t) { [string]([DateTimeOffset]$_.LastWriteTime).ToUnixTimeSeconds() + '|' + $t } } catch {} }",
                timeout=25,
            )
            for linea in salida.splitlines():
                if "|" in linea:
                    ts, ruta = linea.split("|", 1)
                    if os.path.splitext(ruta)[1].lower() in EXTENSIONES:
                        res[ruta.strip()] = float(ts)
        elif sistema == "Darwin":
            r = subprocess.run(["mdfind", "-onlyin", os.path.expanduser("~"), "kMDItemLastUsedDate >= $time.today(-30)"],
                               capture_output=True, text=True, timeout=20)
            for ruta in r.stdout.splitlines()[:600]:
                if os.path.splitext(ruta)[1].lower() in EXTENSIONES:
                    try:
                        res[ruta] = os.path.getatime(ruta)
                    except OSError:
                        pass
        else:
            import xml.etree.ElementTree as ET
            xbel = os.path.expanduser("~/.local/share/recently-used.xbel")
            if os.path.exists(xbel):
                for b in ET.parse(xbel).getroot().iter("bookmark"):
                    ruta = unquote(urlparse(b.get("href", "")).path)
                    if os.path.splitext(ruta)[1].lower() in EXTENSIONES:
                        fecha = b.get("visited") or b.get("modified") or ""
                        try:
                            res[ruta] = datetime.fromisoformat(fecha.replace("Z", "+00:00")).timestamp()
                        except ValueError:
                            res[ruta] = 0
    except Exception:
        pass
    return {r: t for r, t in res.items() if os.path.isfile(r)}


# ───────────── carpetas típicas ─────────────

def carpetas_usuario() -> list:
    casa = os.path.expanduser("~")
    nombres = [("Downloads", 2), ("Descargas", 2), ("Desktop", 3), ("Escritorio", 3), ("Documents", 4), ("Documentos", 4)]
    res = []
    for n, prof in nombres:
        res.append((os.path.join(casa, n), prof, "📥 Descargas" if n in ("Downloads", "Descargas") else
                    "🖥 Escritorio" if n in ("Desktop", "Escritorio") else "📁 Documentos"))
    try:
        for d in os.listdir(casa):
            if d.lower().startswith("onedrive") and os.path.isdir(os.path.join(casa, d)):
                base = os.path.join(casa, d)
                res.append((base, 3, "☁ OneDrive"))
    except OSError:
        pass
    icloud = os.path.join(casa, "Library", "Mobile Documents", "com~apple~CloudDocs")
    res.append((icloud, 3, "☁ iCloud"))
    vistos, final = set(), []
    for ruta, prof, etiqueta in res:
        real = os.path.realpath(ruta)
        if os.path.isdir(ruta) and real not in vistos:
            vistos.add(real)
            final.append((ruta, prof, etiqueta))
    return final


EJEMPLO = "🦥 ejemplo de Perezoso"
PIDE_EJEMPLO = ("ejemplo", "demo", "prueba")


def carpeta_ejemplos():
    """La carpeta ejemplos/ del plugin, para probarlo sin documentos propios."""
    aqui = os.path.dirname(os.path.abspath(__file__))
    for base in (os.environ.get("CLAUDE_PLUGIN_ROOT", ""), os.path.join(aqui, os.pardir, os.pardir, os.pardir)):
        if base:
            d = os.path.normpath(os.path.join(base, "ejemplos"))
            if os.path.isdir(d):
                return d
    return None


def recorrer(base: str, profundidad: int, limite: list, fin: float):
    base = os.path.abspath(base)
    nivel_base = base.rstrip(os.sep).count(os.sep)
    for raiz, dirs, files in os.walk(base):
        if time.time() > fin or limite[0] <= 0:
            return
        if raiz.count(os.sep) - nivel_base >= profundidad:
            dirs[:] = []
        dirs[:] = [d for d in dirs if not d.startswith(".") and d.lower() not in IGNORAR_DIRS]
        for f in files:
            if f.startswith("~$") or f.startswith("."):
                continue
            if os.path.splitext(f)[1].lower() in EXTENSIONES:
                limite[0] -= 1
                yield os.path.join(raiz, f)


# ───────────── puntaje ─────────────

def tokens_pista(pista: str) -> list:
    return [t for t in norm(pista).split() if len(t) > 1 and t not in VACIAS]


def puntaje_nombre(nombre: str, toks: list) -> tuple[float, list]:
    if not toks:
        return 0.0, []
    n = norm(os.path.splitext(nombre)[0])
    palabras = n.split()
    total, aciertos = 0.0, []
    for t in toks:
        if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", n):
            total += 1.0
            aciertos.append(t)
        elif t in n:
            total += 0.8
            aciertos.append(t)
        else:
            for p in palabras:
                sm = difflib.SequenceMatcher(None, t, p)
                if sm.real_quick_ratio() >= 0.8 and sm.quick_ratio() >= 0.8 and sm.ratio() >= 0.8:
                    total += 0.6
                    aciertos.append(t + "≈")
                    break
    return total / len(toks), aciertos


_RE_VERSION = re.compile(r"(?:^|\s)(?:v|ver|version|rev|r)\s?(\d+)(?:\s(\d+))?(?=\s|$)")
_RE_FINAL = re.compile(r"(?:^|\s)(?:final|definitiv[oa]|ultim[oa]|latest)(?=\s|$)")


def clave_version(nombre: str) -> tuple[str, float]:
    """('requerimientos app soda dona rosa', 2.0) para 'Requerimientos App Soda Doña Rosa v2.docx'."""
    n = norm(os.path.splitext(nombre)[0])
    numero = 0.0
    m = _RE_VERSION.search(n)
    if m:
        numero = float(m.group(1)) + (float("0." + m.group(2)) if m.group(2) else 0.0)
    if _RE_FINAL.search(n):
        numero = max(numero, 999.0)
    base = _RE_FINAL.sub(" ", _RE_VERSION.sub(" ", n))
    base = re.sub(r"(?:^|\s)(?:copia|copy|borrador|draft)(?=\s|$)", " ", base)
    return re.sub(r"\s+", " ", base).strip(), numero


def suena_a_requerimientos(nombre: str) -> bool:
    n = " " + norm(nombre) + " "
    return any((" " + p + " ") in n or (len(p) > 5 and p in n) for p in PALABRAS_REQ)


def hace_cuanto(ts: float) -> str:
    if not ts:
        return "fecha desconocida"
    d = datetime.fromtimestamp(ts)
    hoy = datetime.now()
    dias = (hoy.date() - d.date()).days
    if dias == 0:
        return f"hoy {d:%H:%M}"
    if dias == 1:
        return f"ayer {d:%H:%M}"
    if dias < 7:
        return f"hace {dias} días"
    return f"{d:%Y-%m-%d}"


def tamano(b: int) -> str:
    for u in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return f"{b:.0f} {u}"
        b /= 1024
    return f"{b:.0f} TB"


def buscar(pista: str, donde: list, maximo: int, forzar_contenido: bool, presupuesto: float = 12.0) -> dict:
    inicio = time.time()
    toks = tokens_pista(pista)
    candidatos: dict = {}

    def agregar(ruta: str, origen: str, bono: float, uso: float = 0.0):
        try:
            ruta = os.path.abspath(ruta)
            st = os.stat(ruta)
        except OSError:
            return
        c = candidatos.get(ruta)
        if c is None:
            c = {"ruta": ruta, "nombre": os.path.basename(ruta), "origenes": [], "bono": 0.0,
                 "mtime": st.st_mtime, "uso": 0.0, "bytes": st.st_size}
            candidatos[ruta] = c
        if origen not in c["origenes"]:
            c["origenes"].append(origen)
            c["bono"] = max(c["bono"], bono)
        c["uso"] = max(c["uso"], uso)

    # Portapapeles y recientes llaman al sistema (lento): van en paralelo mientras se recorren carpetas
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(max_workers=2)
    fut_portapapeles = pool.submit(portapapeles)
    fut_recientes = pool.submit(recientes)

    # Carpeta actual, carpetas indicadas y carpetas típicas
    limite = [25000]
    fin = inicio + presupuesto
    for f in recorrer(os.getcwd(), 5, limite, fin):
        agregar(f, "📂 carpeta actual", 12)
    for d in donde:
        for f in recorrer(d, 5, limite, fin):
            agregar(f, "📂 carpeta indicada", 20)
    for base, prof, etiqueta in carpetas_usuario():
        for f in recorrer(base, prof, limite, fin):
            agregar(f, etiqueta, 0)
    ejemplos = carpeta_ejemplos()
    if ejemplos:
        for f in recorrer(ejemplos, 1, [50], time.time() + 2):
            if not f.lower().endswith(".md"):  # el .md es copia de la v2
                agregar(f, EJEMPLO, 0)
    pide_ejemplo = any(p in norm(pista) for p in PIDE_EJEMPLO)

    # 1. portapapeles
    copiados, _ = fut_portapapeles.result()
    for r in copiados:
        if os.path.isdir(r):
            for f in recorrer(r, 3, [400], inicio + presupuesto):
                agregar(f, "📋 lo que copiaste", 120)
        else:
            agregar(r, "📋 lo que copiaste", 150)

    # 2. ruta escrita en la pista
    limpia = pista.strip().strip('"').strip("'")
    if limpia.startswith("file://"):
        limpia = unquote(urlparse(limpia).path)
    if limpia and os.path.exists(os.path.expanduser(limpia)):
        r = os.path.expanduser(limpia)
        if os.path.isdir(r):
            for f in recorrer(r, 4, [800], inicio + presupuesto):
                agregar(f, "📂 carpeta indicada", 60)
        else:
            agregar(r, "✍ ruta indicada", 200)

    # 4. documentos abiertos hace poco
    for r, uso in fut_recientes.result().items():
        agregar(r, "🕘 abierto hace poco", 10, uso)
    pool.shutdown(wait=False)

    ahora = time.time()
    for c in candidatos.values():
        motivos = []
        p = c["bono"]
        sn, aciertos = puntaje_nombre(c["nombre"], toks)
        c["coincide_nombre"] = sn
        if sn:
            p += 70 * sn
            motivos.append("nombre: " + ", ".join(aciertos))
        if toks and sn < 0.5 and "📋 lo que copiaste" in c["origenes"]:
            p -= 120  # lo copiado puede ser viejo: si no se parece a la pista, no manda
            c["copiado_no_coincide"] = True
        if EJEMPLO in c["origenes"]:
            # el demo solo gana si lo piden; nunca le quita el puesto a tus documentos
            p += 60 if pide_ejemplo else (-10 if sn >= 0.5 else -60)
            if pide_ejemplo or sn >= 0.5:
                motivos.append("documento de ejemplo del plugin")
        if suena_a_requerimientos(c["nombre"]):
            p += 14
            motivos.append("suena a requerimientos")
        ref = max(c["mtime"], c["uso"])
        dias = (ahora - ref) / 86400 if ref else 9999
        p += 22 if dias < 1 else 16 if dias < 3 else 11 if dias < 14 else 6 if dias < 60 else 2 if dias < 365 else 0
        ext = os.path.splitext(c["nombre"])[1].lower()
        en_cwd = "📂 carpeta actual" in c["origenes"]
        p += 6 if ext in DOC_FUERTES else (4 if en_cwd else 0)
        if ext in {".csv", ".html", ".htm", ".txt"} and not sn:
            p -= 6
        if RUIDO_NOMBRE.match(c["nombre"]) or c["bytes"] < 300:
            p -= 25
        c["puntaje"] = round(p, 1)
        c["motivos"] = motivos
        c["ref"] = ref

    lista = sorted(candidatos.values(), key=lambda c: c["puntaje"], reverse=True)

    def marcar_versiones(lista_):
        """Entre versiones del mismo documento (v1, v2, final…) favorece la más nueva."""
        grupos: dict = {}
        for c in lista_[:80]:
            base, numero = clave_version(c["nombre"])
            c["grupo"], c["version"] = base, numero
            grupos.setdefault(base, []).append(c)
        for miembros in grupos.values():
            if len(miembros) < 2:
                continue
            nueva = max(miembros, key=lambda c: (c["version"], c["ref"], c["bytes"]))
            for c in miembros:
                if c is nueva:
                    c["puntaje"] = round(c["puntaje"] + 5, 1)
                    c["motivos"].append(f"versión más nueva de {len(miembros)}")
                else:
                    c["motivos"].append("hay una versión más nueva")
        lista_.sort(key=lambda c: c["puntaje"], reverse=True)

    marcar_versiones(lista)

    # Si la pista no coincide con ningún nombre: mirar dentro de los más prometedores
    hubo_contenido = False
    if toks and (forzar_contenido or not any(c["coincide_nombre"] >= 0.5 for c in lista[:30])):
        hubo_contenido = True
        revisar = sorted(lista, key=lambda c: (os.path.splitext(c["nombre"])[1].lower() in DOC_FUERTES, c["ref"]),
                         reverse=True)[:40]
        fin_contenido = time.time() + 15
        for c in revisar:
            if time.time() > fin_contenido:
                break
            if c["bytes"] > 40 * 1048576:
                continue
            doc = extraer(c["ruta"])
            texto = norm(doc.texto[:60000])
            if not texto:
                continue
            encontrados = [t for t in toks if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", texto)]
            if encontrados:
                frac = len(encontrados) / len(toks)
                veces = sum(len(re.findall(r"(?<!\w)" + re.escape(t) + r"(?!\w)", texto)) for t in encontrados)
                c["puntaje"] = round(c["puntaje"] + 55 * frac + min(15, veces), 1)
                c["coincide_contenido"] = frac
                c["motivos"].append("adentro habla de: " + ", ".join(encontrados))
        lista.sort(key=lambda c: c["puntaje"], reverse=True)

    top = lista[:maximo]
    confianza = "baja"
    if top:
        a = top[0]
        # El rival es el mejor candidato que NO sea otra versión del mismo documento
        rivales = [c for c in lista[1:] if c.get("grupo") is None or c.get("grupo") != a.get("grupo")]
        b = rivales[0]["puntaje"] if rivales else 0
        fuerte = "✍ ruta indicada" in a["origenes"] or (
            "📋 lo que copiaste" in a["origenes"] and not a.get("copiado_no_coincide"))
        coincide = a.get("coincide_nombre", 0) >= 0.99 or a.get("coincide_contenido", 0) >= 0.99
        if fuerte or (coincide and a["puntaje"] - b >= 15) or len(lista) == 1:
            confianza = "alta"
        elif a.get("coincide_nombre", 0) >= 0.5 or a.get("coincide_contenido", 0) >= 0.5 or (not toks and a["puntaje"] - b >= 20):
            confianza = "media"
    return {"pista": pista, "tokens": toks, "examinados": len(candidatos), "miro_contenido": hubo_contenido,
            "segundos": round(time.time() - inicio, 1), "confianza": confianza, "candidatos": top}


def guardar_texto_copiado() -> int:
    _, texto = portapapeles()
    if len(texto.strip()) < 200:
        print("El portapapeles no tiene un texto largo (copia el texto del documento o correo y vuelve a intentar).")
        return 1
    carpeta = os.path.join(tempfile.gettempdir(), "perezoso")
    os.makedirs(carpeta, exist_ok=True)
    destino = os.path.join(carpeta, "texto-copiado.txt")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"📋 Guardé el texto que copiaste ({len(texto.split())} palabras) en: {destino}")
    print("MEJOR=" + destino)
    print("CONFIANZA=alta")
    return 0


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description="Perezoso 🦥 · encuentra el documento a leer sin escribir rutas")
    ap.add_argument("pista", nargs="*", help="palabras del nombre o del tema, o una ruta")
    ap.add_argument("--donde", action="append", default=[], help="carpeta extra donde buscar (se puede repetir)")
    ap.add_argument("--max", type=int, default=8)
    ap.add_argument("--contenido", action="store_true", help="buscar también dentro de los documentos")
    ap.add_argument("--portapapeles-texto", action="store_true", help="guardar el texto copiado como documento")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.portapapeles_texto:
        return guardar_texto_copiado()

    pista = " ".join(args.pista)
    res = buscar(pista, args.donde, args.max, args.contenido)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
        return 0

    _, texto_copiado = portapapeles() if not res["candidatos"] or not pista else ([], "")
    print(f"🦥 Buscando documento{' · pista: «' + pista + '»' if pista else ''} "
          f"({res['examinados']} documentos revisados en {res['segundos']} s"
          f"{', mirando también adentro' if res['miro_contenido'] else ''})\n")
    if not res["candidatos"]:
        print("No encontré documentos. Pídele al usuario que copie el archivo (Ctrl+C / Cmd+C) o lo arrastre al chat.")
        if len(texto_copiado.strip()) >= 400:
            print(f"PORTAPAPELES_TEXTO={len(texto_copiado.split())} palabras · empieza: «{texto_copiado.strip()[:90]}…»")
            print("   (si es el documento: corre de nuevo con --portapapeles-texto)")
        print("CONFIANZA=ninguna")
        return 1
    for i, c in enumerate(res["candidatos"], 1):
        estrella = "★ " if i == 1 else ""
        carpeta = os.path.dirname(c["ruta"])
        cuando = hace_cuanto(c["ref"])
        print(f"{i}. {estrella}{c['nombre']} — {' + '.join(c['origenes'])} · {cuando} · {tamano(c['bytes'])}")
        if c["motivos"]:
            print(f"   ({' · '.join(c['motivos'])})")
        print(f"   {carpeta}")
    if not pista and len(texto_copiado.strip()) >= 400:
        print(f"\nPORTAPAPELES_TEXTO={len(texto_copiado.split())} palabras · empieza: «{texto_copiado.strip()[:90]}…»")
        print("   (si eso es lo que quiere leer: corre de nuevo con --portapapeles-texto)")
    print()
    print("MEJOR=" + res["candidatos"][0]["ruta"])
    print("CONFIANZA=" + res["confianza"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
