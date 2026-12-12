#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Perezoso 🦥 · extraer_texto.py
Saca el texto de documentos de requerimientos para que Claude los lea por ti.

Uso:
  python extraer_texto.py ARCHIVO_O_CARPETA [...] [--salida RUTA.txt] [--todo] [--imagenes]

Formatos:
  Word (.docx .docm .dotx)  PowerPoint (.pptx .pptm)  Excel (.xlsx .xlsm)
  LibreOffice (.odt .ods .odp)  Web (.html .htm)  .rtf
  Texto (.txt .md .csv .tsv .json .yaml .yml .xml .feature ...)
  PDF (si hay pypdf, pdfplumber, PyMuPDF o pdftotext; si no, Claude lo lee directo)
  Formatos viejos (.doc .xls .ppt) se convierten si LibreOffice está instalado.

Qué conserva para poder citar: títulos (#), numeración de Word (3.1, RF-01...),
páginas aproximadas (--- pág. ~N ---), tablas (| a | b |), hojas y filas de Excel,
diapositivas y notas del presentador, comentarios de revisión, notas al pie y
control de cambios.

Solo usa la librería estándar de Python 3.8+. No se conecta a internet y no
modifica tus archivos. Si el texto es largo (> 25.000 caracteres) lo guarda en un
.txt temporal e imprime la ruta + un índice con números de línea.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from html.parser import HTMLParser
import xml.etree.ElementTree as ET

LIMITE_PANTALLA = 25_000
PALABRAS_POR_MINUTO = 200

NS_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NS_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
NS_S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
NS_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
NS_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
NS_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
NS_MC_FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
NS_DC = "{http://purl.org/dc/elements/1.1/}"
NS_DCT = "{http://purl.org/dc/terms/}"
NS_CP = "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}"
NS_TXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
NS_TAB = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
NS_DRAW = "{urn:oasis:names:tc:opendocument:xmlns:drawing:1.0}"

TIPOS = {}
for _exts, _nombre in (
    ((".docx", ".docm", ".dotx", ".dotm"), "Word"),
    ((".pptx", ".pptm", ".potx"), "PowerPoint"),
    ((".xlsx", ".xlsm", ".xltx"), "Excel"),
    ((".odt",), "LibreOffice Writer"),
    ((".ods",), "LibreOffice Calc"),
    ((".odp",), "LibreOffice Impress"),
    ((".html", ".htm", ".xhtml"), "Página web"),
    ((".rtf",), "RTF"),
    ((".pdf",), "PDF"),
    ((".doc",), "Word antiguo"),
    ((".xls",), "Excel antiguo"),
    ((".ppt",), "PowerPoint antiguo"),
    ((".md", ".markdown"), "Markdown"),
    ((".csv", ".tsv"), "Tabla CSV"),
    ((".json",), "JSON"),
    ((".yaml", ".yml"), "YAML"),
    ((".xml",), "XML"),
    ((".feature",), "Gherkin"),
    ((".txt", ".log", ".ini", ".rst", ".adoc", ".text"), "Texto"),
):
    for _e in _exts:
        TIPOS[_e] = _nombre

EXT_WORD = {".docx", ".docm", ".dotx", ".dotm"}
EXT_PPT = {".pptx", ".pptm", ".potx"}
EXT_XLS = {".xlsx", ".xlsm", ".xltx"}
EXT_ODF = {".odt", ".ods", ".odp"}
EXT_HTML = {".html", ".htm", ".xhtml"}
EXT_VIEJOS = {".doc": "docx", ".xls": "xlsx", ".ppt": "pptx"}
SOPORTADOS = set(TIPOS)
CARPETAS_IGNORADAS = {"node_modules", "__pycache__", ".git", ".venv", "venv", "dist", "build"}


@dataclass
class Documento:
    ruta: str
    tipo: str
    texto: str = ""
    meta: dict = field(default_factory=dict)
    avisos: list = field(default_factory=list)
    error: str | None = None

    @property
    def nombre(self) -> str:
        return os.path.basename(self.ruta)

    @property
    def palabras(self) -> int:
        return len(re.findall(r"\w+", self.texto))


# ───────────────────────────── utilidades ─────────────────────────────

def utf8_stdout() -> None:
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            try:
                flujo.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _val(el, attr=NS_W + "val"):
    return el.get(attr) if el is not None else None


def _xml(z: zipfile.ZipFile, nombre: str):
    try:
        return ET.fromstring(z.read(nombre))
    except KeyError:
        return None


def _resolver(base_dir: str, destino: str) -> str:
    if destino.startswith("/"):
        return destino.lstrip("/")
    return posixpath.normpath(posixpath.join(base_dir, destino))


def _rels(z: zipfile.ZipFile, ruta_rels: str) -> dict:
    raiz = _xml(z, ruta_rels)
    if raiz is None:
        return {}
    return {r.get("Id"): (r.get("Target") or "", r.get("Type") or "") for r in raiz.findall(NS_REL + "Relationship")}


def _limpiar(texto: str) -> str:
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", texto)
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def _ooxml_meta(z: zipfile.ZipFile) -> dict:
    raiz = _xml(z, "docProps/core.xml")
    meta = {}
    if raiz is None:
        return meta
    campos = (
        ("título", NS_DC + "title"),
        ("asunto", NS_DC + "subject"),
        ("autor", NS_DC + "creator"),
        ("creado", NS_DCT + "created"),
        ("modificado", NS_DCT + "modified"),
        ("modificado por", NS_CP + "lastModifiedBy"),
        ("revisión", NS_CP + "revision"),
        ("versión", NS_CP + "version"),
    )
    for clave, tag in campos:
        el = raiz.find(tag)
        if el is not None and el.text and el.text.strip():
            v = el.text.strip()
            meta[clave] = v[:10] if clave in ("creado", "modificado") else v
    return meta


def _contar_media(z: zipfile.ZipFile, prefijo: str) -> int:
    return sum(1 for n in z.namelist() if n.startswith(prefijo) and not n.endswith("/"))


def _aviso_imagenes(doc: Documento, n: int) -> None:
    if n:
        doc.avisos.append(
            f"Tiene {n} imagen(es) (diagramas, mockups, capturas) que no son texto. "
            "Si pueden contener requerimientos, vuelve a correr con --imagenes y míralas."
        )


# ───────────────────────────── Word (.docx) ─────────────────────────────

@dataclass
class _Estilo:
    nivel: int | None
    numid: str | None
    ilvl: int


def _nivel_por_nombre(nombre: str) -> int | None:
    n = (nombre or "").strip().lower()
    if n in ("title", "título", "titulo"):
        return 1
    m = re.match(r"(heading|t[íi]tulo|ttulo|encabezado|berschrift|titre)\s*(\d)", n)
    return int(m.group(2)) if m else None


def _w_estilos(z: zipfile.ZipFile) -> dict:
    raiz = _xml(z, "word/styles.xml")
    res = {}
    if raiz is None:
        return res
    for st in raiz.findall(NS_W + "style"):
        if st.get(NS_W + "type") not in (None, "paragraph"):
            continue
        sid = st.get(NS_W + "styleId") or ""
        nombre = _val(st.find(NS_W + "name")) or ""
        nivel = _nivel_por_nombre(nombre) or _nivel_por_nombre(sid)
        numid, ilvl = None, None
        ppr = st.find(NS_W + "pPr")
        if ppr is not None:
            ol = ppr.find(NS_W + "outlineLvl")
            if nivel is None and ol is not None:
                v = int(_val(ol) or 9)
                nivel = v + 1 if v < 9 else None
            npr = ppr.find(NS_W + "numPr")
            if npr is not None:
                numid = _val(npr.find(NS_W + "numId"))
                il = _val(npr.find(NS_W + "ilvl"))
                ilvl = int(il) if il is not None else None
        if ilvl is None:
            ilvl = (nivel - 1) if nivel else 0
        res[sid] = _Estilo(nivel, numid, ilvl)
    return res


def _w_numeracion(z: zipfile.ZipFile) -> dict:
    raiz = _xml(z, "word/numbering.xml")
    if raiz is None:
        return {}
    abstractos = {}
    for an in raiz.findall(NS_W + "abstractNum"):
        niveles = {}
        for lvl in an.findall(NS_W + "lvl"):
            il = int(lvl.get(NS_W + "ilvl") or 0)
            fmt = _val(lvl.find(NS_W + "numFmt")) or "decimal"
            txt = _val(lvl.find(NS_W + "lvlText"))
            ini = int(_val(lvl.find(NS_W + "start")) or 1)
            niveles[il] = (fmt, txt if txt is not None else f"%{il + 1}.", ini)
        abstractos[an.get(NS_W + "abstractNumId")] = niveles
    nums = {}
    for n in raiz.findall(NS_W + "num"):
        aid = _val(n.find(NS_W + "abstractNumId"))
        overrides = {}
        for ov in n.findall(NS_W + "lvlOverride"):
            so = ov.find(NS_W + "startOverride")
            if so is not None:
                overrides[int(ov.get(NS_W + "ilvl") or 0)] = int(_val(so) or 1)
        nums[n.get(NS_W + "numId")] = (aid, abstractos.get(aid, {}), overrides)
    return nums


def _romano(n: int) -> str:
    pares = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
             (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))
    res = ""
    for v, s in pares:
        while n >= v:
            res += s
            n -= v
    return res or "0"


def _letras(n: int) -> str:
    res = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        res = chr(65 + r) + res
    return res or "A"


def _fmt_num(n: int, fmt: str) -> str:
    if fmt == "decimalZero":
        return f"{n:02d}"
    if fmt == "upperLetter":
        return _letras(n)
    if fmt == "lowerLetter":
        return _letras(n).lower()
    if fmt == "upperRoman":
        return _romano(n)
    if fmt == "lowerRoman":
        return _romano(n).lower()
    return str(n)


class _CtxWord:
    def __init__(self, estilos: dict, nums: dict):
        self.estilos = estilos
        self.nums = nums
        self.out: list[str] = []
        self.pagina = 1
        self.usa_lrpb = False
        self.contadores: dict = {}
        self.vistos: set = set()

    def etiqueta(self, numid: str, ilvl: int) -> str:
        info = self.nums.get(numid)
        if not info:
            return "-"
        aid, niveles, overrides = info
        c = self.contadores.setdefault(aid, [None] * 9)
        if numid not in self.vistos:
            self.vistos.add(numid)
            for lv, ini in overrides.items():
                if 0 <= lv < 9:
                    c[lv] = ini - 1
                    for k in range(lv + 1, 9):
                        c[k] = None
        ilvl = max(0, min(ilvl, 8))
        fmt, plantilla, ini = niveles.get(ilvl, ("decimal", f"%{ilvl + 1}.", 1))
        c[ilvl] = ini if c[ilvl] is None else c[ilvl] + 1
        for k in range(ilvl + 1, 9):
            c[k] = None
        if fmt == "bullet":
            return "-"
        if fmt == "none":
            return ""

        def sub(m):
            k = int(m.group(1)) - 1
            f, _, i = niveles.get(k, ("decimal", "", 1))
            v = c[k] if (0 <= k < 9 and c[k] is not None) else i
            return _fmt_num(v, f)

        return re.sub(r"%(\d)", sub, plantilla).strip() or "-"


_W_SALTAR = {NS_W + "pPr", NS_W + "rPr", NS_W + "del", NS_W + "delText", NS_W + "instrText", NS_MC_FALLBACK}


def _w_texto(el) -> str:
    partes: list[str] = []

    def rec(e):
        for h in e:
            t = h.tag
            if t in _W_SALTAR:
                continue
            if t == NS_W + "t":
                partes.append(h.text or "")
            elif t == NS_W + "tab":
                partes.append(" ")
            elif t in (NS_W + "br", NS_W + "cr"):
                partes.append("\n")
            elif t == NS_W + "noBreakHyphen":
                partes.append("-")
            else:
                rec(h)

    rec(el)
    return "".join(partes)


def _w_saltos(el, usa_lrpb: bool) -> int:
    n = 0

    def rec(e):
        nonlocal n
        for h in e:
            t = h.tag
            if t == NS_MC_FALLBACK:
                continue
            if usa_lrpb and t == NS_W + "lastRenderedPageBreak":
                n += 1
            elif not usa_lrpb and t == NS_W + "br" and h.get(NS_W + "type") == "page":
                n += 1
            elif not usa_lrpb and t == NS_W + "pageBreakBefore" and (_val(h) or "true") not in ("0", "false"):
                n += 1
            rec(h)

    rec(el)
    return n


def _w_parrafo(p, ctx: _CtxWord) -> None:
    saltos = _w_saltos(p, ctx.usa_lrpb)
    if saltos:
        ctx.pagina += saltos
        ctx.out.append(f"--- pág. ~{ctx.pagina} ---")
    texto = re.sub(r"[ \t]+", " ", _w_texto(p)).strip()
    nivel, numid, ilvl = None, None, 0
    ppr = p.find(NS_W + "pPr")
    if ppr is not None:
        ps = ppr.find(NS_W + "pStyle")
        if ps is not None:
            est = ctx.estilos.get(_val(ps))
            if est:
                nivel, numid, ilvl = est.nivel, est.numid, est.ilvl
            else:
                nivel = _nivel_por_nombre(_val(ps) or "")
        ol = ppr.find(NS_W + "outlineLvl")
        if ol is not None:
            v = int(_val(ol) or 9)
            nivel = v + 1 if v < 9 else nivel
        npr = ppr.find(NS_W + "numPr")
        if npr is not None:
            n = _val(npr.find(NS_W + "numId"))
            il = _val(npr.find(NS_W + "ilvl"))
            if n is not None:
                numid = n
            if il is not None:
                ilvl = int(il)
    etiqueta = ctx.etiqueta(numid, ilvl) if numid and numid != "0" else None
    if not texto:
        return
    if nivel:
        pref = "#" * min(nivel, 6) + " "
        ctx.out.append(pref + (etiqueta + " " if etiqueta and etiqueta != "-" else "") + texto)
    elif etiqueta is not None:
        sangria = "  " * ilvl
        ctx.out.append(f"{sangria}{etiqueta} {texto}" if etiqueta else f"{sangria}{texto}")
    else:
        ctx.out.append(texto)


def _w_tabla(tbl, ctx: _CtxWord) -> None:
    filas = []
    for tr in tbl.findall(NS_W + "tr"):
        celdas = []
        for tc in tr.findall(NS_W + "tc"):
            saltos = _w_saltos(tc, ctx.usa_lrpb)
            if saltos:
                ctx.pagina += saltos
            textos = [re.sub(r"\s+", " ", _w_texto(p)).strip() for p in tc.iter(NS_W + "p")]
            celdas.append(" / ".join(t for t in textos if t).replace("|", "/"))
        if any(celdas):
            filas.append("| " + " | ".join(celdas) + " |")
    if filas:
        ctx.out.append("")
        ctx.out.append(filas[0])
        ctx.out.append("|" + "---|" * filas[0].count(" | ") + "---|")
        ctx.out.extend(filas[1:])
        ctx.out.append("")


def _w_bloques(contenedor, ctx: _CtxWord) -> None:
    for h in contenedor:
        if h.tag == NS_W + "p":
            _w_parrafo(h, ctx)
        elif h.tag == NS_W + "tbl":
            _w_tabla(h, ctx)
        elif h.tag == NS_W + "sdt":
            c = h.find(NS_W + "sdtContent")
            if c is not None:
                _w_bloques(c, ctx)
        elif h.tag in (NS_W + "customXml", NS_W + "ins", NS_W + "smartTag"):
            _w_bloques(h, ctx)


def _w_notas(z: zipfile.ZipFile, nombre: str, tag: str) -> list:
    raiz = _xml(z, nombre)
    if raiz is None:
        return []
    res = []
    for n in raiz.findall(NS_W + tag):
        if n.get(NS_W + "type") in ("separator", "continuationSeparator", "continuationNotice"):
            continue
        t = re.sub(r"\s+", " ", " ".join(_w_texto(p) for p in n.findall(NS_W + "p"))).strip()
        if t:
            res.append(t)
    return res


def _w_comentarios(z: zipfile.ZipFile) -> list:
    raiz = _xml(z, "word/comments.xml")
    if raiz is None:
        return []
    res = []
    for c in raiz.findall(NS_W + "comment"):
        autor = c.get(NS_W + "author") or "?"
        fecha = (c.get(NS_W + "date") or "")[:10]
        t = re.sub(r"\s+", " ", " ".join(_w_texto(p) for p in c.iter(NS_W + "p"))).strip()
        if t:
            res.append(f"- ({autor}{', ' + fecha if fecha else ''}) {t}")
    return res


def _w_encabezados(z: zipfile.ZipFile) -> list:
    vistos, res = set(), []
    for n in sorted(z.namelist()):
        if re.match(r"word/(header|footer)\d*\.xml$", n):
            raiz = _xml(z, n)
            if raiz is None:
                continue
            for p in raiz.iter(NS_W + "p"):
                t = re.sub(r"\s+", " ", _w_texto(p)).strip()
                if t and not re.fullmatch(r"[\d\s/|.-]+|p[áa]g(ina)?\.?\s*\d*", t, re.I) and t not in vistos:
                    vistos.add(t)
                    res.append(t)
    return res


def _docx(ruta: str, doc: Documento) -> None:
    with zipfile.ZipFile(ruta) as z:
        raiz = _xml(z, "word/document.xml")
        if raiz is None:
            raise ValueError("no encontré word/document.xml: no parece un Word válido")
        ctx = _CtxWord(_w_estilos(z), _w_numeracion(z))
        ctx.usa_lrpb = any(True for _ in raiz.iter(NS_W + "lastRenderedPageBreak"))
        hay_paginas = ctx.usa_lrpb or any(e.get(NS_W + "type") == "page" for e in raiz.iter(NS_W + "br"))
        if hay_paginas:
            ctx.out.append("--- pág. ~1 ---")
        cuerpo = raiz.find(NS_W + "body")
        if cuerpo is not None:
            _w_bloques(cuerpo, ctx)
        if any(True for _ in raiz.iter(NS_W + "del")) or any(True for _ in raiz.iter(NS_W + "ins")):
            doc.avisos.append(
                "Tiene control de cambios sin aceptar: se muestra la versión con los cambios aplicados "
                "(lo insertado aparece, lo borrado no). Pregunta si esa es la versión vigente."
            )
        extras = []
        notas = _w_notas(z, "word/footnotes.xml", "footnote") + _w_notas(z, "word/endnotes.xml", "endnote")
        if notas:
            extras += ["", "## [Notas al pie]"] + [f"- {n}" for n in notas]
        comentarios = _w_comentarios(z)
        if comentarios:
            extras += ["", "## [Comentarios de revisión dentro del documento]"] + comentarios
            doc.avisos.append(f"Tiene {len(comentarios)} comentario(s) de revisión: suelen esconder dudas y cambios pendientes.")
        encabezados = _w_encabezados(z)
        if encabezados:
            extras += ["", "## [Encabezados y pies de página]"] + [f"- {e}" for e in encabezados]
        doc.texto = "\n".join(ctx.out + extras)
        doc.meta = _ooxml_meta(z)
        if hay_paginas:
            doc.meta["páginas (aprox.)"] = str(ctx.pagina)
        _aviso_imagenes(doc, _contar_media(z, "word/media/"))


# ───────────────────────────── PowerPoint (.pptx) ─────────────────────────────

def _pptx(ruta: str, doc: Documento) -> None:
    with zipfile.ZipFile(ruta) as z:
        nombres = set(z.namelist())
        orden = []
        pres = _xml(z, "ppt/presentation.xml")
        rels = _rels(z, "ppt/_rels/presentation.xml.rels")
        if pres is not None:
            lista = pres.find(NS_P + "sldIdLst")
            if lista is not None:
                for s in lista.findall(NS_P + "sldId"):
                    destino = rels.get(s.get(NS_R + "id"), ("", ""))[0]
                    if destino:
                        orden.append(_resolver("ppt", destino))
        if not orden:
            orden = sorted(
                (n for n in nombres if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)),
            )
        out = []
        for i, sl in enumerate(orden, 1):
            raiz = _xml(z, sl)
            if raiz is None:
                continue
            oculta = raiz.get("show") == "0"
            out.append(f"## Diapositiva {i}" + (" (oculta)" if oculta else ""))
            for p in raiz.iter(NS_A + "p"):
                t = "".join(x.text or "" for x in p.iter(NS_A + "t")).strip()
                if t:
                    out.append(t)
            rel_sl = _rels(z, posixpath.join(posixpath.dirname(sl), "_rels", posixpath.basename(sl) + ".rels"))
            for destino, tipo in rel_sl.values():
                if tipo.endswith("/notesSlide"):
                    notas = _xml(z, _resolver(posixpath.dirname(sl), destino))
                    if notas is None:
                        continue
                    textos = []
                    for p in notas.iter(NS_A + "p"):
                        t = "".join(x.text or "" for x in p.iter(NS_A + "t")).strip()
                        if t and not t.isdigit():
                            textos.append(t)
                    if textos:
                        out.append("Notas del presentador: " + " ".join(textos))
            out.append("")
        doc.texto = "\n".join(out)
        doc.meta = _ooxml_meta(z)
        doc.meta["diapositivas"] = str(len(orden))
        _aviso_imagenes(doc, _contar_media(z, "ppt/media/"))


# ───────────────────────────── Excel (.xlsx) ─────────────────────────────

def _x_formatos_fecha(z: zipfile.ZipFile) -> set:
    raiz = _xml(z, "xl/styles.xml")
    if raiz is None:
        return set()
    custom = {}
    nf = raiz.find(NS_S + "numFmts")
    if nf is not None:
        for f in nf.findall(NS_S + "numFmt"):
            custom[int(f.get("numFmtId") or 0)] = f.get("formatCode") or ""
    fechas = set()
    xfs = raiz.find(NS_S + "cellXfs")
    if xfs is None:
        return fechas
    for i, xf in enumerate(xfs.findall(NS_S + "xf")):
        fid = int(xf.get("numFmtId") or 0)
        if 14 <= fid <= 22 or 27 <= fid <= 36 or 45 <= fid <= 47 or 50 <= fid <= 58:
            fechas.add(i)
        elif fid in custom:
            codigo = re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", custom[fid]).lower()
            if re.search(r"[dy]", codigo):
                fechas.add(i)
    return fechas


def _x_fecha(valor: str) -> str:
    try:
        f = float(valor)
    except ValueError:
        return valor
    base = datetime(1899, 12, 30) + timedelta(days=f)
    return base.strftime("%Y-%m-%d %H:%M") if f % 1 else base.strftime("%Y-%m-%d")


def _xlsx(ruta: str, doc: Documento) -> None:
    with zipfile.ZipFile(ruta) as z:
        compartidas = []
        ss = _xml(z, "xl/sharedStrings.xml")
        if ss is not None:
            for si in ss.findall(NS_S + "si"):
                partes = []
                for h in si:
                    if h.tag == NS_S + "t":
                        partes.append(h.text or "")
                    elif h.tag == NS_S + "r":
                        t = h.find(NS_S + "t")
                        partes.append((t.text or "") if t is not None else "")
                compartidas.append("".join(partes))
        fechas = _x_formatos_fecha(z)
        wb = _xml(z, "xl/workbook.xml")
        rels = _rels(z, "xl/_rels/workbook.xml.rels")
        hojas = []
        if wb is not None and wb.find(NS_S + "sheets") is not None:
            for sh in wb.find(NS_S + "sheets").findall(NS_S + "sheet"):
                destino = rels.get(sh.get(NS_R + "id"), ("", ""))[0]
                if destino:
                    hojas.append((sh.get("name") or "?", _resolver("xl", destino), sh.get("state")))
        out = []
        ocultas = 0
        for nombre, ruta_hoja, estado in hojas:
            raiz = _xml(z, ruta_hoja)
            if raiz is None:
                continue
            oculta = estado in ("hidden", "veryHidden")
            ocultas += oculta
            out.append(f"## Hoja: {nombre}" + (" (oculta)" if oculta else ""))
            for row in raiz.iter(NS_S + "row"):
                celdas = []
                for c in row.findall(NS_S + "c"):
                    ref = c.get("r") or ""
                    tipo = c.get("t")
                    v = c.find(NS_S + "v")
                    if tipo == "s" and v is not None and v.text:
                        idx = int(v.text)
                        valor = compartidas[idx] if idx < len(compartidas) else ""
                    elif tipo == "inlineStr":
                        valor = "".join(x.text or "" for x in c.iter(NS_S + "t"))
                    elif tipo == "b" and v is not None:
                        valor = "VERDADERO" if v.text == "1" else "FALSO"
                    elif v is not None and v.text is not None:
                        valor = v.text
                        if tipo not in ("str", "e") and int(c.get("s") or 0) in fechas:
                            valor = _x_fecha(valor)
                    else:
                        continue
                    valor = re.sub(r"\s+", " ", valor).strip()
                    if valor:
                        col = re.match(r"[A-Z]*", ref).group() or "?"
                        celdas.append(f"{col}: {valor}")
                if celdas:
                    out.append(f"[fila {row.get('r')}] " + " | ".join(celdas))
            out.append("")
        doc.texto = "\n".join(out)
        doc.meta = _ooxml_meta(z)
        doc.meta["hojas"] = str(len(hojas))
        if ocultas:
            doc.avisos.append(f"Tiene {ocultas} hoja(s) oculta(s): se incluyeron, revisa si son vigentes.")
        _aviso_imagenes(doc, _contar_media(z, "xl/media/"))


# ───────────────────────────── LibreOffice (.odt .ods .odp) ─────────────────────────────

def _odf_texto(el) -> str:
    partes = [el.text or ""]
    for h in el:
        if h.tag == NS_TXT + "s":
            partes.append(" " * int(h.get(NS_TXT + "c") or 1))
        elif h.tag == NS_TXT + "tab":
            partes.append(" ")
        elif h.tag == NS_TXT + "line-break":
            partes.append("\n")
        elif h.tag == NS_TXT + "note-citation":
            pass
        else:
            partes.append(_odf_texto(h))
        partes.append(h.tail or "")
    return "".join(partes)


def _odf(ruta: str, doc: Documento) -> None:
    ext = os.path.splitext(ruta)[1].lower()
    with zipfile.ZipFile(ruta) as z:
        raiz = _xml(z, "content.xml")
        if raiz is None:
            raise ValueError("no encontré content.xml")
        out: list[str] = []
        diapositiva = [0]

        def lista(el, nivel):
            for item in el:
                for h in item:
                    if h.tag == NS_TXT + "list":
                        lista(h, nivel + 1)
                    elif h.tag in (NS_TXT + "p", NS_TXT + "h"):
                        t = re.sub(r"\s+", " ", _odf_texto(h)).strip()
                        if t:
                            out.append("  " * nivel + "- " + t)

        def tabla(el):
            nombre = el.get(NS_TAB + "name") or ""
            if ext == ".ods":
                out.append(f"## Hoja: {nombre}")
            fila_n = 0
            for fila in el.iter(NS_TAB + "table-row"):
                fila_n += int(fila.get(NS_TAB + "number-rows-repeated") or 1) if not list(fila) else 1
                celdas, col = [], 0
                for c in fila:
                    rep = int(c.get(NS_TAB + "number-columns-repeated") or 1)
                    t = " / ".join(
                        re.sub(r"\s+", " ", _odf_texto(p)).strip() for p in c.iter(NS_TXT + "p")
                    ).strip(" /")
                    if t:
                        celdas.append(f"{_letras(col + 1)}: {t}" if ext == ".ods" else t)
                    col += min(rep, 1000)
                if celdas:
                    out.append(f"[fila {fila_n}] " + " | ".join(celdas) if ext == ".ods" else "| " + " | ".join(celdas) + " |")
            out.append("")

        def caminar(el):
            for h in el:
                if h.tag == NS_TXT + "h":
                    nivel = int(h.get(NS_TXT + "outline-level") or 1)
                    t = re.sub(r"\s+", " ", _odf_texto(h)).strip()
                    if t:
                        out.append("#" * min(nivel, 6) + " " + t)
                elif h.tag == NS_TXT + "p":
                    t = re.sub(r"[ \t]+", " ", _odf_texto(h)).strip()
                    if t:
                        out.append(t)
                elif h.tag == NS_TXT + "list":
                    lista(h, 0)
                elif h.tag == NS_TAB + "table":
                    tabla(h)
                elif h.tag == NS_DRAW + "page":
                    diapositiva[0] += 1
                    out.append(f"## Diapositiva {diapositiva[0]}")
                    caminar(h)
                    out.append("")
                else:
                    caminar(h)

        caminar(raiz)
        doc.texto = "\n".join(out)
        _aviso_imagenes(doc, _contar_media(z, "Pictures/"))


# ───────────────────────────── HTML, RTF, texto ─────────────────────────────

class _HTML(HTMLParser):
    SALTAR = {"script", "style", "noscript", "template", "svg", "head"}
    BLOQUES = {"p", "div", "br", "tr", "section", "article", "header", "footer", "table", "ul", "ol",
               "pre", "blockquote", "dt", "dd", "main", "nav", "aside", "form", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.saltar = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SALTAR:
            self.saltar += 1
        elif re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in self.BLOQUES:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SALTAR:
            self.saltar = max(0, self.saltar - 1)
        elif tag in self.BLOQUES or re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n")

    def handle_data(self, data):
        if not self.saltar:
            self.out.append(re.sub(r"\s+", " ", data))


_RTF_DESTINOS = {
    "fonttbl", "colortbl", "stylesheet", "info", "pict", "header", "footer", "headerl", "headerr",
    "headerf", "footerl", "footerr", "footerf", "object", "xmlnstbl", "listtable", "listoverridetable",
    "rsidtbl", "generator", "themedata", "colorschememapping", "latentstyles", "datastore", "fldinst",
    "filetbl", "revtbl", "mmathpr", "pgdsctbl", "listtext",
}
_RTF_SIMBOLOS = {"emdash": "—", "endash": "–", "bullet": "•", "lquote": "‘", "rquote": "’",
                 "ldblquote": "“", "rdblquote": "”"}


def _rtf_a_texto(rtf: str) -> str:
    patron = re.compile(r"\\([a-z]{1,32})(-?\d{1,10})?[ ]?|\\'([0-9a-f]{2})|\\([^a-z])|([{}])|[\r\n]+|(.)", re.I | re.S)
    pila, ignorar, ucskip, saltar, out = [], False, 1, 0, []
    for m in patron.finditer(rtf):
        palabra, arg, hexa, car, llave, ch = m.groups()
        if llave:
            saltar = 0
            if llave == "{":
                pila.append((ucskip, ignorar))
            elif pila:
                ucskip, ignorar = pila.pop()
        elif car:
            saltar = 0
            if car == "*":
                ignorar = True
            elif not ignorar:
                out.append({"~": " ", "-": "", "_": "-"}.get(car, car))
        elif palabra:
            saltar = 0
            p = palabra.lower()
            if p in _RTF_DESTINOS:
                ignorar = True
            elif ignorar:
                continue
            elif p in ("par", "line", "sect", "page", "row"):
                out.append("\n")
            elif p in ("tab", "cell"):
                out.append(" | " if p == "cell" else " ")
            elif p in _RTF_SIMBOLOS:
                out.append(_RTF_SIMBOLOS[p])
            elif p == "uc":
                ucskip = int(arg or 1)
            elif p == "u" and arg:
                c = int(arg)
                out.append(chr(c + 0x10000 if c < 0 else c))
                saltar = ucskip
        elif hexa:
            if saltar > 0:
                saltar -= 1
            elif not ignorar:
                out.append(bytes([int(hexa, 16)]).decode("cp1252", "replace"))
        elif ch:
            if saltar > 0:
                saltar -= 1
            elif not ignorar:
                out.append(ch)
    return "".join(out)


def _leer_bytes_como_texto(datos: bytes) -> str:
    if datos[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return datos.decode("utf-16", "replace")
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return datos.decode(enc)
        except UnicodeDecodeError:
            continue
    return datos.decode("latin-1")


def _texto_plano(ruta: str, doc: Documento, desconocido: bool = False) -> None:
    with open(ruta, "rb") as f:
        datos = f.read()
    if desconocido and b"\x00" in datos[:4096] and datos[:2] not in (b"\xff\xfe", b"\xfe\xff"):
        doc.error = "Formato binario que no reconozco. Exporta el documento a PDF, Word o texto."
        return
    texto = _leer_bytes_como_texto(datos)
    ext = os.path.splitext(ruta)[1].lower()
    if ext in EXT_HTML:
        parser = _HTML()
        parser.feed(texto)
        texto = "".join(parser.out)
        texto = re.sub(r"\n[ \t]+", "\n", texto)
    elif ext == ".rtf":
        texto = _rtf_a_texto(texto)
    doc.texto = texto


# ───────────────────────────── PDF ─────────────────────────────

def _pdf(ruta: str, doc: Documento) -> None:
    paginas = None
    motor = ""
    try:
        import pypdf  # type: ignore
        lector = pypdf.PdfReader(ruta)
        if lector.is_encrypted:
            lector.decrypt("")
        paginas = [(p.extract_text() or "") for p in lector.pages]
        motor = "pypdf"
    except ImportError:
        pass
    except Exception as e:  # PDF raro: probamos otro motor
        doc.avisos.append(f"pypdf falló ({type(e).__name__}); probando otro método.")
    if paginas is None:
        try:
            import pdfplumber  # type: ignore
            with pdfplumber.open(ruta) as pdf:
                paginas = [(pg.extract_text() or "") for pg in pdf.pages]
            motor = "pdfplumber"
        except ImportError:
            pass
        except Exception:
            paginas = None
    if paginas is None:
        try:
            import fitz  # type: ignore  (PyMuPDF)
            with fitz.open(ruta) as d:
                paginas = [pg.get_text() for pg in d]
            motor = "PyMuPDF"
        except ImportError:
            pass
        except Exception:
            paginas = None
    if paginas is None and shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", ruta, "-"], capture_output=True, timeout=180)
        if r.returncode == 0:
            paginas = r.stdout.decode("utf-8", "replace").split("\f")
            if paginas and not paginas[-1].strip():
                paginas = paginas[:-1]
            motor = "pdftotext"
    if paginas is None:
        doc.meta["leer_con"] = "Read"
        doc.avisos.append(
            "No hay extractor de PDF instalado (pypdf, pdfplumber, PyMuPDF o pdftotext). "
            "CLAUDE: lee este PDF directamente con tu herramienta Read (soporta PDF; en PDFs "
            "largos usa pages='1-20', '21-40', ...)."
        )
        return
    partes = [f"--- pág. {i} ---\n{t.strip()}" for i, t in enumerate(paginas, 1) if t.strip()]
    doc.texto = "\n\n".join(partes)
    doc.meta["páginas"] = str(len(paginas))
    doc.meta["extraído con"] = motor
    vacias = [i for i, t in enumerate(paginas, 1) if len(t.strip()) < 25]
    if paginas and len(vacias) / len(paginas) > 0.3:
        muestra = ", ".join(map(str, vacias[:15])) + ("…" if len(vacias) > 15 else "")
        doc.avisos.append(
            f"{len(vacias)} de {len(paginas)} páginas casi no tienen texto (págs. {muestra}): "
            "probablemente son escaneos o imágenes. CLAUDE: mira esas páginas con Read."
        )


# ───────────────────────────── formatos viejos ─────────────────────────────

def _buscar_soffice() -> str | None:
    for nombre in ("soffice", "libreoffice"):
        r = shutil.which(nombre)
        if r:
            return r
    for candidato in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    ):
        if os.path.exists(candidato):
            return candidato
    return None


def _viejo(ruta: str, doc: Documento) -> None:
    ext = os.path.splitext(ruta)[1].lower()
    soffice = _buscar_soffice()
    if not soffice:
        doc.error = (
            f"Formato antiguo ({ext}). Ábrelo y usa 'Guardar como' → .{EXT_VIEJOS[ext]} o PDF, "
            "o instala LibreOffice para que se convierta solo."
        )
        return
    tmp = tempfile.mkdtemp(prefix="perezoso-")
    subprocess.run([soffice, "--headless", "--convert-to", EXT_VIEJOS[ext], "--outdir", tmp, ruta],
                   capture_output=True, timeout=240)
    convertido = os.path.join(tmp, os.path.splitext(os.path.basename(ruta))[0] + "." + EXT_VIEJOS[ext])
    if not os.path.exists(convertido):
        doc.error = f"LibreOffice no pudo convertir el {ext}. Guárdalo como .{EXT_VIEJOS[ext]} o PDF."
        return
    sub = extraer(convertido)
    doc.texto, doc.meta, doc.error = sub.texto, sub.meta, sub.error
    doc.avisos = ["Convertido automáticamente con LibreOffice desde formato antiguo."] + sub.avisos


# ───────────────────────────── API principal ─────────────────────────────

def extraer(ruta: str) -> Documento:
    """Extrae el texto de un documento. Nunca lanza excepción: los problemas van en doc.error."""
    ext = os.path.splitext(ruta)[1].lower()
    doc = Documento(ruta=ruta, tipo=TIPOS.get(ext, (ext.lstrip(".").upper() or "sin extensión")))
    try:
        if ext in EXT_WORD:
            _docx(ruta, doc)
        elif ext in EXT_PPT:
            _pptx(ruta, doc)
        elif ext in EXT_XLS:
            _xlsx(ruta, doc)
        elif ext in EXT_ODF:
            _odf(ruta, doc)
        elif ext == ".pdf":
            _pdf(ruta, doc)
        elif ext in EXT_VIEJOS:
            _viejo(ruta, doc)
        else:
            _texto_plano(ruta, doc, desconocido=ext not in SOPORTADOS)
    except zipfile.BadZipFile:
        doc.error = (
            f"No pude abrirlo como {doc.tipo}: está dañado, protegido con contraseña o tiene la "
            "extensión equivocada. Si tiene contraseña, quítala o expórtalo a PDF."
        )
    except FileNotFoundError:
        doc.error = "No existe ese archivo (revisa la ruta)."
    except PermissionError:
        doc.error = "No tengo permiso para leerlo (¿está abierto en otro programa?)."
    except Exception as e:  # noqa: BLE001 - queremos seguir con los demás archivos
        doc.error = f"Error leyendo el archivo: {type(e).__name__}: {e}"
    doc.texto = _limpiar(doc.texto)
    if not doc.error and not doc.texto and doc.meta.get("leer_con") != "Read":
        doc.avisos.append("No encontré texto. Si es un escaneo o una imagen, CLAUDE: míralo con Read.")
    return doc


def expandir(rutas: list) -> list:
    archivos = []
    for r in rutas:
        if os.path.isdir(r):
            for raiz, dirs, files in os.walk(r):
                dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in CARPETAS_IGNORADAS)
                for f in sorted(files):
                    if f.startswith("~$") or f.startswith("."):
                        continue
                    if os.path.splitext(f)[1].lower() in SOPORTADOS:
                        archivos.append(os.path.join(raiz, f))
        else:
            archivos.append(r)
    return archivos


def _tamano(ruta: str) -> str:
    try:
        b = os.path.getsize(ruta)
    except OSError:
        return "?"
    for unidad in ("B", "KB", "MB", "GB"):
        if b < 1024 or unidad == "GB":
            return f"{b:.0f} {unidad}" if unidad == "B" else f"{b:.1f} {unidad}"
        b /= 1024
    return "?"


def encabezado(doc: Documento) -> str:
    lineas = ["═" * 72, f"📄 {doc.nombre} · {doc.tipo} · {_tamano(doc.ruta)}"]
    if doc.meta:
        visibles = {k: v for k, v in doc.meta.items() if k != "leer_con"}
        if visibles:
            lineas.append(" · ".join(f"{k.capitalize()}: {v}" for k, v in visibles.items()))
    if doc.error:
        lineas.append(f"❌ {doc.error}")
    else:
        minutos = max(1, round(doc.palabras / PALABRAS_POR_MINUTO)) if doc.palabras else 0
        if doc.palabras:
            lineas.append(f"📏 {miles(doc.palabras)} palabras · ~{minutos} min de lectura que te ahorras 🦥")
    for a in doc.avisos:
        lineas.append(f"⚠ {a}")
    lineas.append("═" * 72)
    return "\n".join(lineas)


def _indice(texto: str, max_items: int = 80) -> list:
    items = []
    for n, linea in enumerate(texto.splitlines(), 1):
        if linea.startswith("#") or linea.startswith("📄 "):
            items.append((n, linea.strip()))
    if len(items) > max_items:
        items = [(n, l) for n, l in items if l.startswith("📄") or re.match(r"#{1,2} ", l)]
    if len(items) > max_items:
        items = items[:max_items] + [(0, f"… y {len(items) - max_items} títulos más")]
    return items


DIAS_TEXTOS = 7


def carpeta_textos(sub: str = "") -> str:
    """~/.perezoso/textos: aquí van los textos sacados de tus documentos.

    El plugin le permite a Claude leer y escribir SOLO esta carpeta sin pedirte permiso
    (además de sus propios archivos). Lo que tenga más de 7 días se borra solo.
    """
    raiz = os.path.join(os.path.expanduser("~"), ".perezoso", "textos")
    limite = time.time() - DIAS_TEXTOS * 86400
    if os.path.isdir(raiz):
        for actual, _, archivos in os.walk(raiz):
            for n in archivos:
                p = os.path.join(actual, n)
                try:
                    if os.path.getmtime(p) < limite:
                        os.remove(p)
                except OSError:
                    pass
    carpeta = os.path.join(raiz, sub) if sub else raiz
    os.makedirs(carpeta, exist_ok=True)
    return carpeta


def _ruta_temporal(archivos: list) -> str:
    clave = "|".join(os.path.abspath(a) + str(os.path.getmtime(a) if os.path.exists(a) else "") for a in archivos)
    h = hashlib.sha1(clave.encode("utf-8")).hexdigest()[:8]
    base = os.path.splitext(os.path.basename(archivos[0]))[0] if len(archivos) == 1 else "varios-documentos"
    base = re.sub(r"[^\w.-]+", "_", base)[:60]
    return os.path.join(carpeta_textos(), f"{base}-{h}.txt")


def extraer_imagenes(archivos: list) -> list:
    carpeta = carpeta_textos("imagenes")
    os.makedirs(carpeta, exist_ok=True)
    guardadas = []
    for a in archivos:
        if not zipfile.is_zipfile(a):
            continue
        stem = re.sub(r"[^\w.-]+", "_", os.path.splitext(os.path.basename(a))[0])[:40]
        with zipfile.ZipFile(a) as z:
            for n in z.namelist():
                if re.match(r"(word|ppt|xl)/media/[^/]+\.(png|jpe?g|gif|bmp|webp)$|Pictures/[^/]+\.(png|jpe?g|gif|webp)$", n, re.I):
                    destino = os.path.join(carpeta, f"{stem}-{posixpath.basename(n)}")
                    with open(destino, "wb") as f:
                        f.write(z.read(n))
                    guardadas.append(destino)
    return guardadas


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(
        description="Perezoso 🦥 · extrae el texto de documentos de requerimientos.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("rutas", nargs="+", help="archivos o carpetas")
    ap.add_argument("--salida", help="guardar el texto completo en este archivo .txt")
    ap.add_argument("--todo", action="store_true", help="imprimir todo aunque sea muy largo")
    ap.add_argument("--imagenes", action="store_true", help="extraer las imágenes incrustadas para verlas")
    args = ap.parse_args(argv)

    archivos = expandir(args.rutas)
    if not archivos:
        print("No encontré documentos compatibles en esa ruta.")
        return 2
    docs = [extraer(a) for a in archivos]
    bloques = [encabezado(d) + ("\n" + d.texto if d.texto else "") for d in docs]
    completo = "\n\n".join(bloques) + "\n"
    total = sum(d.palabras for d in docs)

    if args.salida or (len(completo) > LIMITE_PANTALLA and not args.todo):
        destino = args.salida or _ruta_temporal(archivos)
        with open(destino, "w", encoding="utf-8") as f:
            f.write(completo)
        for d in docs:
            print(encabezado(d))
        print()
        print(f"📝 Texto completo guardado en: {destino}")
        print(f"   {miles(len(completo))} caracteres · {miles(len(completo.splitlines()))} líneas · {miles(total)} palabras")
        print("   CLAUDE: léelo con Read por partes (offset/limit de ~400 líneas), guiándote por este índice:")
        for n, linea in _indice(completo):
            print(f"   {('L' + str(n)).rjust(7) if n else '       '}  {linea[:110]}")
    else:
        print(completo)
        if len(docs) > 1:
            print(f"Total: {len(docs)} documentos · {miles(total)} palabras · "
                  f"~{max(1, round(total / PALABRAS_POR_MINUTO))} min de lectura ahorrados 🦥")

    if args.imagenes:
        imgs = extraer_imagenes(archivos)
        if imgs:
            print(f"\n🖼  {len(imgs)} imagen(es) extraídas (míralas con Read):")
            for i in imgs:
                print(f"   {i}")
        else:
            print("\n🖼  No hay imágenes PNG/JPG/GIF incrustadas.")

    return 0 if all(not d.error for d in docs) else 1


if __name__ == "__main__":
    sys.exit(main())
