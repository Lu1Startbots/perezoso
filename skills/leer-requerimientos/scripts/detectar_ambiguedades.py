#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Perezoso 🦥 · detectar_ambiguedades.py
Marca las palabras vagas de un documento de requerimientos (español e inglés),
con su ubicación, para convertirlas en preguntas al cliente.

Uso:
  python detectar_ambiguedades.py DOCUMENTO [--max N] [--todo] [--json]

DOCUMENTO: cualquier formato que entienda extraer_texto.py, un .txt ya extraído,
o "-" para leer de la entrada estándar.

Es una heurística: encuentra candidatos, no veredictos. Claude debe descartar
las falsas alarmas y quedarse con lo que cambia alcance, costo o aceptación.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extraer_texto import extraer, miles, utf8_stdout  # noqa: E402

CATEGORIAS = [
    {
        "nombre": "Alcance abierto",
        "pista": "Lista sin cerrar: puede volverse trabajo infinito. Pide la lista completa.",
        "patrones": [
            r"etc\.?", r"entre otr[oa]s", r"y dem[áa]s", r"y similares", r"y m[áa]s", r"tales como",
            r"(?:incluyendo|incluye),? (?:pero )?(?:no limitado|sin limitarse) a", r"sin limitarse a",
            r"cualquier(?:a)?", r"todo tipo de",
            r"tod[oa]s? l[oa]s? (?:funcionalidades|funciones|reportes|informes|pantallas|m[óo]dulos|integraciones)",
            r"seg[úu]n (?:sea )?(?:necesario|se requiera|corresponda)", r"cuando sea necesario",
            r"si aplica", r"en su caso", r"a futuro", r"reportes? vari[oa]s|vari[oa]s (?:reportes?|informes?)",
            r"and so on", r"etc", r"including but not limited to", r"as (?:needed|required|appropriate|necessary)",
            r"such as", r"any(?:thing)?", r"all (?:the )?(?:features|reports|screens|modules)", r"if applicable",
            r"in the future",
        ],
    },
    {
        "nombre": "Pendiente / sin definir",
        "pista": "Está explícitamente sin definir: bloquea estimar. Pregunta fecha y responsable de definirlo.",
        "patrones": [
            r"(?-i:TBD|TBC|TBA|TODO|FIXME|XXX)", r"por definir", r"por confirmar", r"a definir", r"a confirmar",
            r"pendientes?", r"\?{2,}", r"to be (?:defined|determined|confirmed)",
        ],
    },
    {
        "nombre": "Subjetivo / no medible",
        "pista": "¿Cómo se mide? Pide un número o un criterio que se pueda probar.",
        "patrones": [
            r"f[áa]cil(?:es|mente)?", r"sencill[oa]s?|sencillamente", r"simples?", r"intuitiv[oa]s?",
            r"amigables?", r"user[- ]friendly", r"r[áa]pid[oa]s?|r[áa]pidamente", r"[áa]gil(?:es)?|[áa]gilmente",
            r"eficien(?:te|tes|temente)", r"eficaz(?:mente)?", r"robust[oa]s?", r"flexibles?", r"modern[oa]s?",
            r"atractiv[oa]s?", r"bonit[oa]s?", r"elegantes?", r"[óo]ptim[oa]s?|[óo]ptimamente",
            r"adecuad[oa]s?|adecuadamente", r"apropiad[oa]s?|apropiadamente", r"suficientes?|suficientemente",
            r"razonables?|razonablemente", r"alto rendimiento", r"escalables?", r"de (?:alta )?calidad",
            r"confiables?", r"potentes?", r"innovador(?:a|es|as)?", r"lo (?:m[áa]s|menos) \w+ posible",
            r"mejores pr[áa]cticas", r"est[áa]ndar(?:es)? de la industria", r"a satisfacci[óo]n",
            r"(?:ser|estar|sea|sean|est[ée]n?) segur[oa]s?", r"(?:muy|totalmente|altamente) segur[oa]s?",
            r"easy|easily", r"intuitive", r"(?:user[- ])?friendly", r"fast|quick(?:ly)?", r"efficient(?:ly)?",
            r"robust", r"flexible", r"modern", r"optimal", r"adequate(?:ly)?", r"appropriate(?:ly)?",
            r"sufficient(?:ly)?", r"reasonabl[ey]", r"scalable", r"reliable", r"seamless(?:ly)?",
            r"state[- ]of[- ]the[- ]art", r"best practices", r"industry standards?",
        ],
    },
    {
        "nombre": "Obligación débil",
        "pista": "¿Obligatorio u opcional? 'Debería/podría' abre discusiones en la entrega.",
        "patrones": [
            r"deber[íi]an?", r"podr[íi]an?", r"se recomienda", r"idealmente", r"preferible(?:mente)?",
            r"preferentemente", r"opcional(?:es|mente)?", r"de ser posible|en lo posible|si es posible",
            r"en la medida de lo posible", r"se valorar[áa]n?", r"deseables?",
            r"should", r"could", r"may", r"might", r"ideally", r"if possible", r"preferably", r"optional(?:ly)?",
        ],
    },
    {
        "nombre": "Cantidad o tiempo vago",
        "pista": "Pide la cifra: cuántos, cuánto, en cuánto tiempo, con qué frecuencia.",
        "patrones": [
            r"algun[oa]s", r"vari[oa]s", r"much[oa]s", r"poc[oa]s", r"la mayor[íi]a", r"aproximadamente",
            r"aprox\.?", r"alrededor de", r"casi", r"frecuentes?|frecuentemente", r"normalmente", r"generalmente",
            r"a veces", r"en tiempo real", r"lo antes posible|cuanto antes", r"(?-i:ASAP)", r"pronto",
            r"inmediat[oa]s?|inmediatamente", r"oportun[oa]s?|oportunamente", r"peri[óo]dic[oa]s?|peri[óo]dicamente",
            r"masiv[oa]s?", r"gran(?:des)? (?:cantidad|volumen|n[úu]mero)", r"alta disponibilidad",
            r"some", r"several", r"many", r"few", r"most", r"approximately|approx\.?", r"around",
            r"real[- ]time", r"soon", r"immediately", r"periodically", r"large (?:number|volume|amount)",
            r"high availability", r"as soon as possible",
        ],
    },
    {
        "nombre": "Lógica ambigua",
        "pista": "¿Uno, el otro o ambos?",
        "patrones": [r"y/o", r"and/or"],
    },
    {
        "nombre": "Sin responsable (voz pasiva)",
        "pista": "¿Quién lo hace: el sistema, el usuario, el administrador, el cliente?",
        "patrones": [
            r"se (?:debe|deber[áa]n?|notificar[áa]|enviar[áa]|validar[áa]|aprobar[áa]|revisar[áa]|generar[áa]|"
            r"registrar[áa]|realizar[áa]|gestionar[áa]|actualizar[áa]|verificar[áa]|asignar[áa]|informar[áa]|"
            r"comunicar[áa]|entregar[áa]|proporcionar[áa]|definir[áa]|coordinar[áa])",
            r"ser[áa]n? (?:validad|aprobad|revisad|notificad|enviad|gestionad|generad|registrad|definid|asignad|"
            r"entregad|coordinad)[oa]s?",
            r"(?:will|shall|must|should) be (?:validated|approved|reviewed|sent|notified|handled|managed|"
            r"generated|defined|assigned|provided)",
        ],
    },
    {
        "nombre": "Referencia externa vaga",
        "pista": "Depende de algo que no está en el documento: pide ese anexo, sistema o ejemplo.",
        "patrones": [
            r"(?:el|la|los|las) (?:sistemas?|procesos?|formatos?|plataformas?|aplicaci[óo]n|app|p[áa]gina|sitio) actual(?:es)?",
            r"igual (?:que|a)", r"similar (?:a|al)", r"parecid[oa]s? a", r"como (?:el|la) (?:anterior|actual|de siempre)",
            r"(?:ver|seg[úu]n|conforme a|de acuerdo (?:con|a)) (?:el |la |los |las )?(?:anexo|documento|manual|normativa|reglamento|pol[íi]tica)s?",
            r"(?:current|existing|legacy) system", r"same as", r"similar to", r"like the (?:old|current|existing)",
            r"see (?:annex|appendix|attachment)",
        ],
    },
]

for _c in CATEGORIAS:
    _c["regex"] = re.compile(r"(?<!\w)(?:" + "|".join(_c["patrones"]) + r")(?!\w)", re.IGNORECASE)

PREFIJOS_IGNORADOS = ("═", "📄", "📏", "⚠", "❌", "📝", "|---")


def _fragmento(linea: str, ini: int, fin: int, ancho: int = 55) -> str:
    a = max(0, ini - ancho)
    b = min(len(linea), fin + ancho)
    s = linea[a:ini] + "«" + linea[ini:fin] + "»" + linea[fin:b]
    s = re.sub(r"\s+", " ", s).strip()
    return ("…" if a > 0 else "") + s + ("…" if b < len(linea) else "")


def analizar(texto: str) -> dict:
    hallazgos = []
    titulo, pagina = "", ""
    for n, linea in enumerate(texto.splitlines(), 1):
        s = linea.strip()
        if not s or s.startswith(PREFIJOS_IGNORADOS):
            continue
        m = re.match(r"--- p[áa]g\. (~?\d+) ---", s)
        if m:
            pagina = m.group(1)
            continue
        if s.startswith("#"):
            titulo = s.lstrip("#").strip()
        fila = re.match(r"\[fila (\d+)\]", s)
        for cat in CATEGORIAS:
            for m in cat["regex"].finditer(linea):
                partes = []
                if pagina:
                    partes.append(f"pág.{pagina}")
                if titulo and not s.startswith("#"):
                    partes.append("§" + titulo[:45])
                if fila:
                    partes.append(f"fila {fila.group(1)}")
                partes.append(f"L{n}")
                hallazgos.append({
                    "categoria": cat["nombre"],
                    "termino": m.group(0),
                    "linea": n,
                    "ubicacion": " · ".join(partes),
                    "fragmento": _fragmento(linea, m.start(), m.end()),
                })
    palabras = len(re.findall(r"\w+", texto))
    densidad = (len(hallazgos) * 1000 / palabras) if palabras else 0.0
    if densidad < 10:
        semaforo = "🟢 bastante claro"
    elif densidad < 25:
        semaforo = "🟡 tiene zonas grises"
    else:
        semaforo = "🔴 muy ambiguo"
    return {"palabras": palabras, "total": len(hallazgos), "densidad": round(densidad, 1),
            "semaforo": semaforo, "hallazgos": hallazgos}


def imprimir(nombre: str, res: dict, maximo: int | None) -> None:
    print(f"🦥 Detector de ambigüedades · {nombre}")
    print(f"{miles(res['palabras'])} palabras · {res['total']} alertas · "
          f"{str(res['densidad']).replace('.', ',')} por cada 1.000 palabras → {res['semaforo']}")
    print("(heurístico: revisa cada alerta, algunas son falsas alarmas)\n")
    if not res["total"]:
        print("No encontré palabras vagas típicas. Igual revisa que cada requerimiento sea medible.")
        return
    for cat in CATEGORIAS:
        items = [h for h in res["hallazgos"] if h["categoria"] == cat["nombre"]]
        if not items:
            continue
        print(f"▸ {cat['nombre']} ({len(items)}) — {cat['pista']}")
        mostrar = items if maximo is None else items[:maximo]
        for h in mostrar:
            print(f"  • «{h['termino']}» — {h['ubicacion']}: {h['fragmento']}")
        if len(items) > len(mostrar):
            resto = Counter(h["termino"].lower() for h in items[len(mostrar):])
            print(f"  (+{len(items) - len(mostrar)} más: " + ", ".join(f"{t} ×{c}" for t, c in resto.most_common(8)) + ")")
        print()
    top = Counter(h["termino"].lower() for h in res["hallazgos"]).most_common(10)
    print("Más repetidas: " + " · ".join(f"{t} ×{c}" for t, c in top))


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description="Perezoso 🦥 · detector de ambigüedades en requerimientos")
    ap.add_argument("documento", help='archivo a revisar, o "-" para entrada estándar')
    ap.add_argument("--max", type=int, default=10, help="máximo de alertas por categoría (por defecto 10)")
    ap.add_argument("--todo", action="store_true", help="mostrar todas las alertas")
    ap.add_argument("--json", action="store_true", help="salida en JSON")
    args = ap.parse_args(argv)

    if args.documento == "-":
        texto, nombre = sys.stdin.read(), "entrada estándar"
    else:
        doc = extraer(args.documento)
        if doc.error:
            print(f"❌ {doc.nombre}: {doc.error}")
            return 1
        if not doc.texto:
            print(f"⚠ {doc.nombre}: no hay texto que revisar. " + " ".join(doc.avisos))
            return 1
        texto, nombre = doc.texto, doc.nombre
    res = analizar(texto)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        imprimir(nombre, res, None if args.todo else args.max)
    return 0


if __name__ == "__main__":
    sys.exit(main())
