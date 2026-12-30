#!/usr/bin/env python3
"""La revisión obligatoria antes de enseñar un vídeo vertical.

    python3 scripts/revisar_video.py pieza.mp4 [otra.mp4 …] [--cierre 2.4]

Mira: 9:16, vídeo y audio de la misma duración, planos casi quietos de 1,2 s o más (menos en el cierre), negros, silencios y cortes de sonido, y volumen de
-16 a -13 LUFS con picos bajo -1 dB. Deja `pieza.mp4.hoja.jpg`: dos imágenes por segundo de los primeros 6 s y una por segundo del resto.
Sale con 1 si algo falla. **No ve caras tapadas ni textos mal escritos, y no oye:** la hoja hay que mirarla y el vídeo, escucharlo.
"""
import argparse
import json
import re
import subprocess
import sys


def ff(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit(f"ffmpeg: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'error'}")
    return r


def hoja(v, total):
    """Los primeros 6 s a dos por segundo y después todo a una por segundo, en una sola imagen."""
    destino, filas = f"{v}.hoja.jpg", max(1, -(-int(total + 0.999) // 12))
    ff("-y", "-i", v, "-filter_complex", f"[0:v]split[a][b];[a]trim=0:6,fps=2,scale=160:-2,tile=12x1:padding=4:color=white[x];[b]fps=1,scale=160:-2,tile=12x{filas}:padding=4:color=gray[y];[x][y]vstack",
       "-frames:v", "1", "-q:v", "3", destino)
    return destino


def revisar(v, cierre=2.4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,duration:stream_side_data=rotation:format=duration", "-of", "json", v], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{v}: no se pudo abrir")
    info = json.loads(r.stdout)
    por_tipo = {s["codec_type"]: s for s in info["streams"]}
    if "video" not in por_tipo:
        raise SystemExit(f"{v}: no tiene vídeo")
    vid, fallos = por_tipo["video"], []
    dur = lambda s: float(s.get("duration") or info["format"]["duration"])
    total, (w, h) = dur(vid), (vid["width"], vid["height"])
    if any(abs(int(x.get("rotation", 0))) == 90 for x in vid.get("side_data_list", [])):
        w, h = h, w
    if abs(w / h - 9 / 16) > 0.01 or w < 720:
        fallos.append(f"mide {w}×{h}: se espera 9:16 y 720 de ancho o más")
    if not 3 <= total <= 90:
        fallos.append(f"dura {total:.0f} s: un reel va de 3 a 90")
    out = ff("-i", v, "-vf", "freezedetect=n=-60dB:d=1.2,blackdetect=d=0.2:pix_th=0.05", "-an", "-f", "null", "-").stderr
    inicios, duran = re.findall(r"freeze_start: ([\d.]+)", out), re.findall(r"freeze_duration: ([\d.]+)", out)
    for i, ini in enumerate(map(float, inicios)):  # si llega quieto al final, ffmpeg no dice cuánto duró
        fin = ini + float(duran[i]) if i < len(duran) else total
        if min(fin, total - cierre) - ini >= 1.2:
            fallos.append(f"quieto {fin - ini:.1f} s desde el {ini:.1f}")
    fallos += [f"negro en el {float(x):.1f}" for x in re.findall(r"black_start:([\d.]+)", out)]
    lufs = pico = None
    if "audio" not in por_tipo:
        fallos.append("sin sonido")
    else:
        if abs(total - dur(por_tipo["audio"])) > 0.15:
            fallos.append(f"vídeo de {total:.2f} s y audio de {dur(por_tipo['audio']):.2f} s")
        out = ff("-i", v, "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-").stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", out)[-1])
        pico = float(re.findall(r"Peak:\s+(-?[\d.]+|-inf)", out)[-1])
        if not -16 <= lufs <= -13:
            fallos.append(f"volumen de {lufs:.1f} LUFS: va entre -16 y -13")
        if pico > -1:
            fallos.append(f"pico de {pico:.1f} dB: va bajo -1")
        crudo = ff("-i", v, "-vn", "-af", "aresample=48000,asetnsamples=4800,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-", "-f", "null", "-").stdout
        niveles = [-90.0 if x in ("-inf", "nan") else float(x) for x in re.findall(r"RMS_level=(\S+)", crudo)][:-6]
        i = 0
        while i < len(niveles):
            j = i
            while j < len(niveles) and niveles[j] < -30:
                j += 1
            if j - i >= 4:
                fallos.append(f"el sonido se corta del {i / 10:.1f} al {j / 10:.1f}")
            i = j + 1
    return {"fallos": fallos, "segundos": total, "lufs": lufs, "pico": pico, "hoja": hoja(v, total)}


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("videos", nargs="+")
    a.add_argument("--cierre", type=float, default=2.4, help="segundos finales que pueden quedar quietos")
    o = a.parse_args()
    mal = False
    for v in o.videos:
        r = revisar(v, o.cierre)
        mal |= bool(r["fallos"])
        print(f"{'FALLA' if r['fallos'] else 'bien '} {v} · {r['segundos']:.1f} s · {r['lufs']} LUFS · pico {r['pico']} · mira {r['hoja']}")
        for x in r["fallos"]:
            print("   -", x)
    sys.exit(mal)
