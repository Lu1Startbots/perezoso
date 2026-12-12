#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Perezoso 🦥 · comparar_versiones.py
Compara dos versiones de un documento de requerimientos (cualquier formato que
entienda extraer_texto.py) y muestra qué se agregó, se quitó o cambió.

Uso:
  python comparar_versiones.py VERSION_VIEJA VERSION_NUEVA [--salida cambios.txt] [--todo]

Marca con ⚠ los cambios que tocan números, fechas, dinero u obligatoriedad
(debe/debería/opcional/no), que son los que suelen mover alcance, plazo o precio.
"""
from __future__ import annotations

import argparse
import difflib
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extraer_texto import extraer, miles, utf8_stdout  # noqa: E402

LIMITE_PANTALLA = 25_000
SENSIBLE = re.compile(
    r"\d|[$€£¢₡%]|\b(?:no|nunca|siempre|debe|deber[áa]n?|deber[íi]an?|podr[áa]n?|podr[íi]an?|opcional|"
    r"obligatori[oa]s?|ilimitad[oa]s?|m[áa]ximo|m[íi]nimo|hasta|desde|antes|despu[ée]s|d[íi]as?|semanas?|"
    r"meses|horas?|must|shall|should|may|not|never|unlimited)\b",
    re.IGNORECASE,
)


def parrafos(texto: str) -> list:
    """Lista de (texto_normalizado, titulo_vigente, pagina)."""
    res, titulo, pagina = [], "", ""
    for linea in texto.splitlines():
        s = linea.strip()
        if not s or s.startswith("|---"):
            continue
        m = re.match(r"--- p[áa]g\. (~?\d+) ---", s)
        if m:
            pagina = m.group(1)
            continue
        if s.startswith("#"):
            titulo = s.lstrip("#").strip()
        # Quita la numeración automática de listas ("7.", "b)", "-") para que renumerar no cuente como cambio
        s = re.sub(r"^(?:\d+(?:\.\d+)*[.)]|[a-zA-Z][.)]|[-•])\s+", "", s)
        res.append((re.sub(r"\s+", " ", s), titulo, pagina))
    return res


def _acortar(palabras: list, maximo: int = 10) -> str:
    if len(palabras) <= maximo:
        return " ".join(palabras)
    return " ".join(palabras[:4]) + " … " + " ".join(palabras[-4:])


def diff_palabras(a: str, b: str) -> tuple[str, bool]:
    pa, pb = a.split(), b.split()
    sm = difflib.SequenceMatcher(None, pa, pb, autojunk=False)
    out, sensible = [], False
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            out.append(_acortar(pa[i1:i2]))
            continue
        borrado, agregado = " ".join(pa[i1:i2]), " ".join(pb[j1:j2])
        if SENSIBLE.search(borrado) or SENSIBLE.search(agregado):
            sensible = True
        if borrado:
            out.append(f"[-{borrado}-]")
        if agregado:
            out.append(f"{{+{agregado}+}}")
    return " ".join(x for x in out if x), sensible


def _donde(item) -> str:
    _, titulo, pagina = item
    partes = []
    if pagina:
        partes.append(f"pág.{pagina}")
    if titulo:
        partes.append("§" + titulo[:50])
    return " · ".join(partes) or "inicio"


def comparar(viejo: list, nuevo: list) -> tuple[list, dict]:
    ta, tb = [p[0] for p in viejo], [p[0] for p in nuevo]
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    lineas, stats = [], {"iguales": 0, "nuevos": 0, "eliminados": 0, "modificados": 0, "sensibles": 0}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            stats["iguales"] += i2 - i1
            continue
        a_blk, b_blk = list(range(i1, i2)), list(range(j1, j2))
        pares = []
        if op == "replace":
            usados = set()
            for i in a_blk:
                mejor, mejor_r = None, 0.0
                for j in b_blk:
                    if j in usados:
                        continue
                    r = difflib.SequenceMatcher(None, ta[i], tb[j], autojunk=False).ratio()
                    if r > mejor_r:
                        mejor, mejor_r = j, r
                if mejor is not None and mejor_r >= 0.45:
                    usados.add(mejor)
                    pares.append((i, mejor))
            emparejados_a = {i for i, _ in pares}
            solo_a = [i for i in a_blk if i not in emparejados_a]
            solo_b = [j for j in b_blk if j not in usados]
        else:
            solo_a, solo_b = (a_blk, []) if op == "delete" else ([], b_blk)
        for i in solo_a:
            stats["eliminados"] += 1
            marca = " ⚠" if SENSIBLE.search(ta[i]) else ""
            stats["sensibles"] += bool(marca)
            lineas.append(f"➖ ELIMINADO{marca} — {_donde(viejo[i])}\n   {ta[i]}")
        for i, j in pares:
            stats["modificados"] += 1
            d, sensible = diff_palabras(ta[i], tb[j])
            stats["sensibles"] += sensible
            lineas.append(f"✏️ CAMBIÓ{' ⚠' if sensible else ''} — antes {_donde(viejo[i])} → ahora {_donde(nuevo[j])}\n   {d}")
        for j in solo_b:
            stats["nuevos"] += 1
            marca = " ⚠" if SENSIBLE.search(tb[j]) else ""
            stats["sensibles"] += bool(marca)
            lineas.append(f"➕ NUEVO{marca} — {_donde(nuevo[j])}\n   {tb[j]}")
    stats["similitud"] = round(sm.ratio() * 100)
    return lineas, stats


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description="Perezoso 🦥 · compara dos versiones de un documento")
    ap.add_argument("viejo")
    ap.add_argument("nuevo")
    ap.add_argument("--salida", help="guardar el reporte completo en este archivo")
    ap.add_argument("--todo", action="store_true", help="imprimir todo aunque sea largo")
    args = ap.parse_args(argv)

    docs = [extraer(args.viejo), extraer(args.nuevo)]
    for d in docs:
        if d.error or not d.texto:
            print(f"❌ {d.nombre}: {d.error or 'sin texto. ' + ' '.join(d.avisos)}")
            print("CLAUDE: si es un PDF sin extractor o escaneado, lee ambas versiones con Read y compáralas por sección.")
            return 1
    lineas, st = comparar(parrafos(docs[0].texto), parrafos(docs[1].texto))
    cabecera = [
        f"🦥 Comparación: {docs[0].nombre}  →  {docs[1].nombre}",
        f"Palabras: {miles(docs[0].palabras)} → {miles(docs[1].palabras)} · Similitud: {st['similitud']} %",
        f"➕ {st['nuevos']} nuevos · ➖ {st['eliminados']} eliminados · ✏️ {st['modificados']} modificados · "
        f"{st['iguales']} sin cambios · ⚠ {st['sensibles']} tocan números, fechas, dinero u obligatoriedad",
        "Leyenda: [-texto borrado-] {+texto agregado+}",
        "",
    ]
    if not lineas:
        cabecera.append("No hay diferencias de texto entre las dos versiones.")
    reporte = "\n".join(cabecera) + "\n" + "\n\n".join(lineas) + "\n"
    if args.salida or (len(reporte) > LIMITE_PANTALLA and not args.todo):
        destino = args.salida or os.path.join(tempfile.gettempdir(), "perezoso", "comparacion.txt")
        os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
        with open(destino, "w", encoding="utf-8") as f:
            f.write(reporte)
        print("\n".join(cabecera))
        sensibles = [l for l in lineas if "⚠" in l.split("\n", 1)[0]]
        if sensibles:
            print("Primeros cambios ⚠ (los más importantes):\n")
            print("\n\n".join(sensibles[:12]))
        print(f"\n📝 Reporte completo ({miles(len(lineas))} cambios) en: {destino}")
        print("   CLAUDE: léelo completo con Read por partes antes de resumir.")
    else:
        print(reporte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
