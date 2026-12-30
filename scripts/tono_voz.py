#!/usr/bin/env python3
"""¿La locución suena viva o plana? Mide el tono y cuánto sube y baja.

    uv run --with numpy python scripts/tono_voz.py toma.mp3 [otra.mp3 …]

Referencia de una sola voz de hombre: las tomas que gustaron variaban de 10 a 15 semitonos; las que «sonaban tristes», de 3 a 5. Con otra voz, compárala con una toma suya que
guste. Se mide la voz sola, sin música. No reemplaza escucharla.
"""
import subprocess
import sys

import numpy as np


def medir(ruta):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"{ruta}: no se pudo leer")
    x, tonos = np.frombuffer(r.stdout, np.int16) / 32768, []
    for i in range(0, len(x) - 800, 160):
        w = x[i:i + 800] * np.hanning(800)
        if np.sqrt((w ** 2).mean()) < 0.02:
            continue
        a = np.correlate(w, w, "full")[799:]
        k = 40 + a[40:230].argmax()  # de 70 a 400 Hz
        if a[k] / a[0] > 0.45:
            tonos.append(16000 / k)
    if len(tonos) < 20:
        return None
    st = 12 * np.log2(np.array(tonos) / np.median(tonos))
    return {"segundos": len(x) / 16000, "tono": float(np.median(tonos)), "variacion": float(np.percentile(st, 90) - np.percentile(st, 10))}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        m = medir(p)
        print(f"{p}: " + (f"{m['segundos']:.1f} s · {m['tono']:.0f} Hz · varía {m['variacion']:.1f} semitonos · {'plana' if m['variacion'] < 6 else 'viva' if m['variacion'] >= 10 else 'intermedia'}" if m else "no se oye voz suficiente"))
