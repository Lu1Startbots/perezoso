#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Perezoso 🦥 · hablar.py
Convierte un guion en audio con la voz que elijas y lo abre en tu reproductor.

Uso básico:
  python hablar.py GUION.txt                  usa tu voz preferida (o la del sistema)
  python hablar.py --texto "Hola"             texto directo
  python hablar.py --catalogo                 motores disponibles, voces sugeridas y tu preferencia
  python hablar.py --probar --motor edge --voz es-CR-MariaNeural    escuchar una muestra
  python hablar.py --motor edge --voz es-CR-MariaNeural --guardar-preferencia
  python hablar.py --listar-voces --motor edge

Motores (elige con --motor o guarda tu preferencia):
  sistema  Voz que ya trae tu compu (Windows SAPI, macOS say, Linux espeak-ng).
           Sin instalar nada, 100 % local.                          → .wav / .aiff
  edge     Voces neuronales de Microsoft Edge (muy naturales, gratis, sin cuenta).
           Requiere: pip install edge-tts. OJO: el texto viaja a Microsoft.   → .mp3
  piper    Voces neuronales LOCALES (github.com/OHF-Voice/piper1-gpl). Sin internet
           después de bajar la voz. Requiere: pip install piper-tts + --descargar-voz.  → .wav
  servidor Cualquier servidor de voz con API estilo OpenAI (POST /v1/audio/speech):
           VoiceStudio, Kokoro-FastAPI, LocalAI, openedai-speech…
           --url http://127.0.0.1:3900 --voz NOMBRE [--modelo M] [--clave-env VARIABLE]
  comando  Cualquier repo de voz con línea de comandos. Plantilla con {entrada} {salida} {voz}:
           --comando "mi-tts --file {entrada} --out {salida} --voice {voz}" --extension .wav

Otras opciones: --guardar RUTA, --directo (solo motor sistema), --velocidad -3..3,
--idioma es, --no-abrir, --descargar-voz NOMBRE (piper), --ver-preferencia.
La preferencia se guarda en ~/.perezoso/voz.json (las claves NUNCA se guardan: van en
una variable de entorno cuyo nombre sí se guarda).
"""
from __future__ import annotations

import argparse
import base64
import importlib
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

PALABRAS_POR_MINUTO_VOZ = 150
CARPETA = os.path.join(os.path.expanduser("~"), ".perezoso")
PREFERENCIA = os.path.join(CARPETA, "voz.json")
VOCES_PIPER = os.path.join(CARPETA, "voces")
MUESTRA = ("Hola, soy Perezoso. Me leí tu documento completo para que tú no tengas que hacerlo. "
           "Lo importante cabe en un minuto: te lo cuento.")

SUGERIDAS = {
    "sistema": "Windows: Sabina (México), Helena o Laura (España) · Mac: Paulina (México), Mónica (España) · Linux: es-419",
    "edge": "es-CR-MariaNeural, es-CR-JuanNeural (Costa Rica) · es-MX-DaliaNeural, es-MX-JorgeNeural (México) · "
            "es-CO-SalomeNeural (Colombia) · es-AR-ElenaNeural (Argentina) · es-ES-ElviraNeural, es-ES-AlvaroNeural (España) · "
            "es-US-PalomaNeural (EE. UU.) · lista completa: --listar-voces --motor edge",
    "piper": "es_MX-claude-high, es_MX-ald-medium (México) · es_AR-daniela-high (Argentina) · "
             "es_ES-davefx-medium, es_ES-sharvard-medium (España) · muestras: rhasspy.github.io/piper-samples",
    "servidor": "depende del servidor: VoiceStudio (debpalash/VoiceStudio, local, clonación de voz), "
                "Kokoro-FastAPI, LocalAI… usa el nombre de voz que te muestre su interfaz",
    "comando": "cualquier repo de voz de GitHub que tenga línea de comandos",
}
INSTALAR = {
    "edge": "pip install edge-tts",
    "piper": "pip install piper-tts   y luego   python hablar.py --descargar-voz es_MX-claude-high",
}


def utf8_stdout() -> None:
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            try:
                flujo.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


# ───────────── texto ─────────────

def limpiar_para_voz(t: str) -> str:
    """Quita markdown, emojis, URLs y tablas para que la voz no lea símbolos."""
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"^\s*\|?\s*:?-{3,}.*$", "", t, flags=re.M)
    t = t.replace("|", ", ")
    t = re.sub(r"^\s{0,3}#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"^\s*(?:[-*+•]|\d+[.)])\s+", "", t, flags=re.M)
    t = re.sub(r"\*\*|__|\*|~~", "", t)
    t = re.sub("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍⃣]", "", t)
    t = t.replace("→", ", ").replace("≈", "aproximadamente ").replace("&", " y ")
    lineas = []
    for linea in t.splitlines():
        s = re.sub(r"\s+", " ", linea).strip(" ,")
        if not s:
            lineas.append("")
            continue
        if s[-1] not in ".!?:;…":
            s += "."
        lineas.append(s)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lineas)).strip()


def trozos(texto: str, maximo: int = 3500) -> list:
    """Parte el texto por párrafos/frases para servidores con límite de caracteres."""
    partes, actual = [], ""
    for frase in re.split(r"(?<=[.!?…])\s+|\n{2,}", texto):
        if len(actual) + len(frase) + 1 > maximo and actual:
            partes.append(actual.strip())
            actual = ""
        actual += frase + " "
    if actual.strip():
        partes.append(actual.strip())
    return partes


# ───────────── preferencia ─────────────

def leer_preferencia() -> dict:
    try:
        with open(PREFERENCIA, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def guardar_preferencia(pref: dict) -> None:
    os.makedirs(CARPETA, exist_ok=True)
    limpio = {k: v for k, v in pref.items() if v not in (None, "") and k != "clave"}
    with open(PREFERENCIA, "w", encoding="utf-8") as f:
        json.dump(limpio, f, ensure_ascii=False, indent=2)
    print(f"💾 Preferencia guardada en {PREFERENCIA}: " + ", ".join(f"{k}={v}" for k, v in limpio.items()))


def _modulo(*nombres):
    for n in nombres:
        try:
            return importlib.import_module(n)
        except ImportError:
            continue
    return None


def piper_voces_bajadas() -> list:
    if not os.path.isdir(VOCES_PIPER):
        return []
    return sorted(f[:-5] for f in os.listdir(VOCES_PIPER) if f.endswith(".onnx"))


def disponible(motor: str) -> tuple[bool, str]:
    if motor == "sistema":
        return True, "incluido"
    if motor == "edge":
        return (_modulo("edge_tts") is not None, "instalado" if _modulo("edge_tts") else "falta: " + INSTALAR["edge"])
    if motor == "piper":
        if _modulo("piper_tts", "piper") is None:
            return False, "falta: " + INSTALAR["piper"]
        voces = piper_voces_bajadas()
        return (bool(voces), ("voces: " + ", ".join(voces)) if voces else
                "instalado, falta bajar una voz: --descargar-voz es_MX-claude-high")
    if motor == "servidor":
        return True, "listo para configurar con --url (y --voz, --modelo, --clave-env)"
    if motor == "comando":
        return True, "listo para configurar con --comando \"herramienta {entrada} {salida} {voz}\""
    return False, "motor desconocido"


def elegir_motor(pedido: str | None, pref: dict) -> str:
    if pedido:
        return pedido
    if pref.get("motor"):
        return pref["motor"]
    ok, _ = disponible("piper")
    return "piper" if ok else "sistema"


# ───────────── reproducir ─────────────

EXT_AUDIO = (".wav", ".mp3", ".aiff", ".aif", ".ogg", ".opus", ".flac", ".m4a", ".aac")


def _sin_ext_audio(ruta: str) -> str:
    """Quita la extensión solo si es de audio ("Pliego v2.1" se queda igual)."""
    raiz, ext = os.path.splitext(ruta)
    return raiz if ext.lower() in EXT_AUDIO else ruta


def _abrir(ruta: str) -> None:
    sistema = platform.system()
    try:
        if sistema == "Windows":
            os.startfile(ruta)  # type: ignore[attr-defined]
        elif sistema == "Darwin":
            subprocess.Popen(["open", ruta])
        else:
            subprocess.Popen(["xdg-open", ruta], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:  # noqa: BLE001
        print(f"⚠ No pude abrir el reproductor ({e}). Abre el archivo a mano: {ruta}")


# ───────────── motor: sistema ─────────────

def _ps_literal(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def _powershell(script: str, timeout: int) -> subprocess.CompletedProcess:
    codificado = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    exe = shutil.which("powershell") or shutil.which("powershell.exe") or "powershell.exe"
    return subprocess.run([exe, "-NoProfile", "-NonInteractive", "-EncodedCommand", codificado],
                          capture_output=True, timeout=timeout)


def sistema_windows(txt, salida, voz, idioma, velocidad, listar, timeout) -> int:
    script = f"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voces = @($s.GetInstalledVoices() | Where-Object {{ $_.Enabled }} | ForEach-Object {{ $_.VoiceInfo }})
if ({'$true' if listar else '$false'}) {{
  $voces | ForEach-Object {{ Write-Output ("VOZ_DISPONIBLE=" + $_.Name + " (" + $_.Culture.Name + ")") }}
  exit 0
}}
$elegida = $null
$pedida = {_ps_literal(voz)}
if ($pedida) {{ $elegida = $voces | Where-Object {{ $_.Name -like ('*' + $pedida + '*') }} | Select-Object -First 1 }}
if (-not $elegida) {{ $elegida = $voces | Where-Object {{ $_.Culture.Name -like ({_ps_literal(idioma)} + '*') }} | Select-Object -First 1 }}
if ($elegida) {{ $s.SelectVoice($elegida.Name); Write-Output ("VOZ=" + $elegida.Name) }} else {{ Write-Output "VOZ=SIN_VOZ_DEL_IDIOMA" }}
$s.Rate = {max(-10, min(10, velocidad * 2))}
$texto = [System.IO.File]::ReadAllText({_ps_literal(txt)}, [System.Text.Encoding]::UTF8)
$wav = {_ps_literal(salida or "")}
if ($wav) {{ $s.SetOutputToWaveFile($wav) }} else {{ $s.SetOutputToDefaultAudioDevice() }}
$s.Speak($texto)
$s.Dispose()
Write-Output "OK"
"""
    r = _powershell(script, timeout)
    out = r.stdout.decode("utf-8", "replace")
    for linea in out.splitlines():
        if linea.startswith("VOZ_DISPONIBLE="):
            print("  • " + linea.split("=", 1)[1])
        elif linea.startswith("VOZ=SIN_VOZ_DEL_IDIOMA"):
            print(f"⚠ No hay voz del sistema para '{idioma}': se usó la de por defecto y puede sonar rara.")
            print("  Instala una: Configuración → Hora e idioma → Idioma y región → Agregar idioma → Español")
            print("  (con 'Texto a voz' marcado). O usa una voz mejor: --motor edge o --motor piper.")
        elif linea.startswith("VOZ="):
            print(f"🗣  Voz: {linea.split('=', 1)[1]} (sistema)")
    if r.returncode != 0 or (not listar and "OK" not in out):
        print("❌ Windows no pudo generar el audio:", r.stderr.decode("utf-8", "replace")[-600:])
        return 1
    return 0


def sistema_mac(txt, salida, voz, idioma, velocidad, listar, timeout) -> int:
    r = subprocess.run(["say", "-v", "?"], capture_output=True, text=True)
    voces = []
    for linea in r.stdout.splitlines():
        m = re.match(r"(.+?)\s{2,}([a-z]{2}[_-][A-Za-z0-9]+)", linea)
        if m:
            voces.append((m.group(1).strip(), m.group(2)))
    if listar:
        for n, loc in voces:
            print(f"  • {n} ({loc})")
        return 0
    elegida = next((n for n, _ in voces if voz and voz.lower() in n.lower()), None) or \
        next((n for n, loc in voces if loc.lower().startswith(idioma.lower())), None)
    cmd = ["say", "-r", str(175 + velocidad * 20), "-f", txt]
    if elegida:
        cmd[1:1] = ["-v", elegida]
        print(f"🗣  Voz: {elegida} (sistema)")
    else:
        print(f"⚠ No hay voz para '{idioma}'. Ajustes → Accesibilidad → Contenido leído → Voz del sistema.")
    if salida:
        cmd += ["-o", salida]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print("❌ say falló:", r.stderr[-600:])
        return 1
    return 0


def sistema_linux(txt, salida, voz, idioma, velocidad, listar, timeout) -> int:
    motor = shutil.which("espeak-ng") or shutil.which("espeak")
    if listar:
        print(subprocess.run([motor, "--voices=" + idioma], capture_output=True, text=True).stdout if motor
              else "No hay espeak-ng instalado.")
        return 0
    if motor:
        variante = voz or ("es-419" if idioma.startswith("es") and "ng" in os.path.basename(motor) else idioma)
        cmd = [motor, "-v", variante, "-s", str(165 + velocidad * 15), "-f", txt] + (["-w", salida] if salida else [])
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            print("❌ espeak falló:", r.stderr[-600:])
            return 1
        print(f"🗣  Voz: {os.path.basename(motor)} ({variante})")
        return 0
    print("❌ No encontré un motor de voz del sistema. Instala uno: sudo apt install espeak-ng  (o usa --motor edge/piper)")
    return 2


def motor_sistema(txt, salida, o, listar=False) -> int:
    f = {"Windows": sistema_windows, "Darwin": sistema_mac}.get(platform.system(), sistema_linux)
    return f(txt, salida, o.voz, o.idioma, o.velocidad, listar, o.timeout)


# ───────────── motor: edge ─────────────

def motor_edge(txt, salida, o, listar=False) -> int:
    if _modulo("edge_tts") is None:
        print("❌ Falta edge-tts. Instálalo con:  " + INSTALAR["edge"])
        return 3
    if listar:
        r = subprocess.run([sys.executable, "-m", "edge_tts", "--list-voices"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        for linea in r.stdout.splitlines():
            if linea.lower().startswith(o.idioma.lower() + "-"):
                print("  • " + re.sub(r"\s{2,}", " · ", linea.strip()))
        return 0 if r.returncode == 0 else 1
    voz = o.voz or "es-MX-DaliaNeural"
    print("🌐 Voz neuronal de Microsoft Edge: el guion se envía a su servicio para convertirlo en audio.")
    cmd = [sys.executable, "-m", "edge_tts", "--file", txt, "--voice", voz,
           f"--rate={o.velocidad * 10:+d}%", "--write-media", salida, "--no-progress"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=o.timeout)
    if r.returncode != 0 or not os.path.exists(salida):
        print("❌ edge-tts falló (¿sin internet o voz mal escrita?):", (r.stderr or r.stdout)[-600:])
        return 1
    print(f"🗣  Voz: {voz} (edge)")
    return 0


# ───────────── motor: piper ─────────────

def descargar_voz_piper(nombre: str) -> int:
    if _modulo("piper_tts", "piper") is None:
        print("❌ Falta piper. Instálalo con:  pip install piper-tts")
        return 3
    os.makedirs(VOCES_PIPER, exist_ok=True)
    for modulo in ("piper_tts.download_voices", "piper.download_voices"):
        r = subprocess.run([sys.executable, "-m", modulo, nombre, "--data-dir", VOCES_PIPER],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        if r.returncode == 0 and os.path.exists(os.path.join(VOCES_PIPER, nombre + ".onnx")):
            print(f"✅ Voz {nombre} lista en {VOCES_PIPER}")
            return 0
    print(f"❌ No pude bajar la voz {nombre}. Revisa el nombre en rhasspy.github.io/piper-samples\n{(r.stderr or '')[-400:]}")
    return 1


def motor_piper(txt, salida, o, listar=False) -> int:
    mod = _modulo("piper_tts", "piper")
    if listar:
        print("  Bajadas: " + (", ".join(piper_voces_bajadas()) or "ninguna"))
        print("  Sugeridas en español: " + SUGERIDAS["piper"])
        return 0
    if mod is None:
        print("❌ Falta piper. Instálalo con:  " + INSTALAR["piper"])
        return 3
    voces = piper_voces_bajadas()
    voz = o.voz or (voces[0] if voces else "")
    modelo = os.path.join(VOCES_PIPER, voz + ".onnx")
    if not voz or not os.path.exists(modelo):
        print(f"❌ No tengo la voz '{voz or '(ninguna)'}' bajada. Bájala con:  python hablar.py --descargar-voz es_MX-claude-high")
        return 3
    import wave
    with open(txt, encoding="utf-8") as f:
        texto = f.read()
    voice = mod.PiperVoice.load(modelo)
    with wave.open(salida, "wb") as w:
        if hasattr(voice, "synthesize_wav"):
            voice.synthesize_wav(texto, w)
        else:
            voice.synthesize(texto, w)
    print(f"🗣  Voz: {voz} (piper, local)")
    return 0


# ───────────── motor: servidor (API estilo OpenAI) ─────────────

def motor_servidor(txt, salida, o, listar=False) -> int:
    url = (o.url or "").rstrip("/")
    if not url:
        print("❌ Falta --url del servidor (ej. http://127.0.0.1:3900 para VoiceStudio, o el de tu Kokoro-FastAPI).")
        return 3
    if listar:
        print("  Las voces dependen del servidor: míralas en su interfaz o documentación.")
        return 0
    clave = os.environ.get(o.clave_env or "PEREZOSO_TTS_KEY", "")
    formato = "wav" if salida.lower().endswith(".wav") else "mp3"
    with open(txt, encoding="utf-8") as f:
        partes = trozos(f.read())
    audio = []
    for i, parte in enumerate(partes, 1):
        cuerpo = {"model": o.modelo or "tts-1", "input": parte, "voice": o.voz or "alloy",
                  "response_format": formato, "speed": round(1 + o.velocidad * 0.1, 2)}
        req = urllib.request.Request(url + "/v1/audio/speech", data=json.dumps(cuerpo).encode("utf-8"),
                                     headers={"Content-Type": "application/json",
                                              **({"Authorization": "Bearer " + clave} if clave else {})})
        try:
            with urllib.request.urlopen(req, timeout=max(120, o.timeout)) as resp:
                audio.append(resp.read())
        except urllib.error.HTTPError as e:
            print(f"❌ El servidor respondió {e.code} en la parte {i}/{len(partes)}: {e.read()[:300].decode('utf-8', 'replace')}")
            if e.code in (401, 403):
                print(f"   Pon la clave en la variable de entorno {o.clave_env or 'PEREZOSO_TTS_KEY'} (no se guarda en archivos).")
            return 1
        except (urllib.error.URLError, OSError) as e:
            print(f"❌ No pude conectar con {url} ({e}). ¿Está encendido el servidor de voz?")
            return 1
    if formato == "wav" and len(audio) > 1:
        import io
        import wave
        with wave.open(salida, "wb") as out:
            for j, bloque in enumerate(audio):
                with wave.open(io.BytesIO(bloque)) as w:
                    if j == 0:
                        out.setparams(w.getparams())
                    out.writeframes(w.readframes(w.getnframes()))
    else:
        with open(salida, "wb") as f:
            for bloque in audio:
                f.write(bloque)
    print(f"🗣  Voz: {o.voz or 'alloy'} (servidor {url})")
    return 0


# ───────────── motor: comando ─────────────

def motor_comando(txt, salida, o, listar=False) -> int:
    if not o.comando:
        print('❌ Falta --comando, ej.: --comando "mi-tts --file {entrada} --out {salida} --voice {voz}"')
        return 3
    if listar:
        print("  Las voces dependen de tu herramienta.")
        return 0
    partes = shlex.split(o.comando, posix=(os.name != "nt"))
    partes = [p.strip('"') if os.name == "nt" else p for p in partes]
    cmd = [p.replace("{entrada}", txt).replace("{salida}", salida).replace("{voz}", o.voz or "") for p in partes]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=o.timeout)
    if r.returncode != 0 or not os.path.exists(salida):
        print(f"❌ El comando falló (código {r.returncode}): {(r.stderr or r.stdout)[-600:]}")
        return 1
    print(f"🗣  Voz: {o.voz or '(la de tu herramienta)'} (comando)")
    return 0


MOTORES = {"sistema": motor_sistema, "edge": motor_edge, "piper": motor_piper,
           "servidor": motor_servidor, "comando": motor_comando}
EXTENSION = {"edge": ".mp3", "piper": ".wav", "servidor": ".mp3"}


def catalogo(pref: dict) -> None:
    print("🦥 Voces de Perezoso\n")
    print("Tu preferencia: " + (", ".join(f"{k}={v}" for k, v in pref.items()) if pref else
                                "ninguna (se usa piper si tiene una voz bajada; si no, la del sistema)"))
    print()
    for m, desc in (("sistema", "voz de tu compu · local · sin instalar nada"),
                    ("edge", "neuronal muy natural · gratis · ONLINE (el guion va a Microsoft)"),
                    ("piper", "neuronal · LOCAL sin internet · ~60 MB por voz"),
                    ("servidor", "tu servidor de voz (VoiceStudio, Kokoro-FastAPI, LocalAI…) · API estilo OpenAI"),
                    ("comando", "cualquier repo de voz con línea de comandos")):
        ok, estado = disponible(m)
        print(f"{'✅' if ok else '⬜'} {m:9} — {desc}")
        print(f"   estado: {estado}")
        print(f"   voces sugeridas: {SUGERIDAS[m]}\n")


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description="Perezoso 🦥 · te lee un texto en voz alta con la voz que elijas",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("archivo", nargs="?", help="archivo .txt o .md con el guion")
    ap.add_argument("--texto", help="texto directo en vez de archivo")
    ap.add_argument("--motor", choices=sorted(MOTORES), help="sistema, edge, piper, servidor o comando")
    ap.add_argument("--voz", help="nombre (o parte del nombre) de la voz")
    ap.add_argument("--velocidad", type=int, help="-3 (lento) a 3 (rápido)")
    ap.add_argument("--idioma", default=None, help="código de idioma para elegir voz (es, en, pt…)")
    ap.add_argument("--url", help="motor servidor: URL base, ej. http://127.0.0.1:3900")
    ap.add_argument("--modelo", help="motor servidor: modelo (por defecto tts-1)")
    ap.add_argument("--clave-env", help="motor servidor: NOMBRE de la variable de entorno con la clave")
    ap.add_argument("--comando", help="motor comando: plantilla con {entrada} {salida} {voz}")
    ap.add_argument("--extension", help="motor comando: extensión del audio (.wav, .mp3…)")
    ap.add_argument("--guardar", help="ruta del audio a crear (por defecto, junto al guion)")
    ap.add_argument("--directo", action="store_true", help="hablar ya por los parlantes (solo motor sistema)")
    ap.add_argument("--no-abrir", action="store_true", help="no abrir el reproductor al terminar")
    ap.add_argument("--catalogo", action="store_true", help="motores, estado, voces sugeridas y preferencia")
    ap.add_argument("--listar-voces", action="store_true", help="voces del motor elegido")
    ap.add_argument("--probar", action="store_true", help="decir una frase de muestra con la voz elegida")
    ap.add_argument("--guardar-preferencia", action="store_true", help="recordar motor/voz/velocidad/url/comando")
    ap.add_argument("--ver-preferencia", action="store_true")
    ap.add_argument("--descargar-voz", metavar="NOMBRE", help="bajar una voz de piper (ej. es_MX-claude-high)")
    args = ap.parse_args(argv)

    pref = leer_preferencia()
    if args.ver_preferencia:
        print(json.dumps(pref, ensure_ascii=False, indent=2) if pref else "Sin preferencia guardada.")
        return 0
    if args.catalogo:
        catalogo(pref)
        return 0
    if args.descargar_voz:
        return descargar_voz_piper(args.descargar_voz)

    motor = elegir_motor(args.motor, pref)
    misma = motor == pref.get("motor")

    class O:  # opciones efectivas: lo que pidas > tu preferencia (si es del mismo motor) > por defecto
        pass
    o = O()
    for campo, defecto in (("voz", ""), ("velocidad", 0), ("idioma", "es"), ("url", ""), ("modelo", ""),
                           ("clave_env", ""), ("comando", ""), ("extension", "")):
        valor = getattr(args, campo)
        if valor is None or valor == "":
            valor = pref.get(campo, defecto) if (misma or campo in ("velocidad", "idioma")) else defecto
        setattr(o, campo, valor)

    if args.guardar_preferencia:
        guardar_preferencia({"motor": motor, "voz": o.voz, "velocidad": o.velocidad or None, "idioma": o.idioma,
                             "url": o.url, "modelo": o.modelo, "clave_env": o.clave_env, "comando": o.comando,
                             "extension": o.extension})
        if not (args.archivo or args.texto or args.probar):
            return 0

    if args.listar_voces:
        print(f"Voces del motor {motor}:")
        o.timeout = 60
        return MOTORES[motor]("", "", o, listar=True)

    if args.probar:
        bruto, base = MUESTRA, os.path.join(tempfile.gettempdir(), "perezoso", f"muestra-{motor}")
    elif args.texto:
        bruto, base = args.texto, os.path.join(tempfile.gettempdir(), "perezoso", "audio")
    elif args.archivo:
        with open(args.archivo, encoding="utf-8-sig", errors="replace") as f:
            bruto = f.read()
        base = os.path.splitext(os.path.abspath(args.archivo))[0]
    else:
        ap.error("dame un archivo .txt, usa --texto, --probar o --catalogo")
        return 2

    limpio = limpiar_para_voz(bruto)
    if not limpio:
        print("❌ El texto quedó vacío después de limpiarlo.")
        return 1
    os.makedirs(os.path.join(tempfile.gettempdir(), "perezoso"), exist_ok=True)
    guion = os.path.join(tempfile.gettempdir(), "perezoso", "guion-voz.txt")
    with open(guion, "w", encoding="utf-8") as f:
        f.write(limpio)

    palabras = len(limpio.split())
    segundos = palabras * 60 / PALABRAS_POR_MINUTO_VOZ
    duracion = (f"{max(5, round(segundos / 5) * 5)} s" if segundos < 60
                else f"{round(segundos / 60)} min")
    o.timeout = 180 + palabras
    if args.directo and motor != "sistema":
        print("⚠ --directo solo funciona con el motor sistema; creo el archivo y lo abro.")
    directo = args.directo and motor == "sistema"
    extension = o.extension or EXTENSION.get(motor) or (".aiff" if platform.system() == "Darwin" else ".wav")
    # --guardar con extensión de audio se respeta; sin extensión, la pone el motor
    pedida = None
    if args.guardar:
        pedida = args.guardar if args.guardar != _sin_ext_audio(args.guardar) else args.guardar + extension
    salida = None if directo else (pedida or base + extension)
    if salida:
        os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)

    print(f"🦥 Preparando ~{duracion} de audio ({palabras} palabras) con el motor {motor}…")
    try:
        codigo = MOTORES[motor](guion, salida, o)
    except subprocess.TimeoutExpired:
        print("❌ Se tardó demasiado generando el audio.")
        codigo = 1
    if codigo != 0:
        if motor != "sistema":
            print("↪ Probando con la voz del sistema para que igual lo escuches…")
            o.voz = ""
            ext_sistema = ".aiff" if platform.system() == "Darwin" else ".wav"
            salida = None if args.directo else (_sin_ext_audio(args.guardar) if args.guardar else base) + ext_sistema
            codigo = motor_sistema(guion, salida, o)
        if codigo != 0:
            print("CLAUDE: entrega el guion como texto y sugiere el lector en voz alta del teléfono o del navegador.")
            return codigo
    if salida and os.path.exists(salida):
        mb = os.path.getsize(salida) / 1_048_576
        print(f"🎧 Audio listo: {salida} ({mb:.1f} MB, ~{duracion})")
        if not args.no_abrir:
            _abrir(salida)
            print("▶  Abierto en tu reproductor.")
    elif directo:
        print("✅ Listo, ya te lo leí.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
