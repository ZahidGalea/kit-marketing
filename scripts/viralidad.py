#!/usr/bin/env python3
"""La nota de viralidad de un vídeo sin pagar, de 0 a 100, y qué le falta.

    python3 scripts/viralidad.py pieza.mp4 --linea "Producto principal" [--sin-voz]     mide y dice qué contestar
    python3 scripts/viralidad.py --prueba resultados.csv                                compara la nota con lo que pasó

El programa mide duración y ratos quietos. Lo demás son ocho preguntas de sí o no que se contestan MIRANDO la hoja de contacto entera; quedan en `marca/viralidad.json`,
junto a la huella del archivo: si el vídeo cambia, se borran y hay que mirarlo otra vez.

Los pesos salen de 19 reels de una sola marca, así que orientan. `resultados.csv` (`pieza,personas`, más `guardados` si se tiene) dice si en la tuya aciertan. Se cambian en
`marca/marca.json`, campo `viralidad`: `publico` (0 a 15 por línea, según lo lejos que llega cada una) y `pesos`.
"""
import argparse
import csv
import hashlib
import json
import subprocess
from pathlib import Path

PREGUNTAS = {
    "ensena": "¿Enseña cómo se hace, cómo funciona o cuánto vale algo?",
    "completo": "¿Cubre un tema entero, por pasos, y no un solo dato?",
    "tabla": "¿Se ven valores, un orden o una lista que se consulta después?",
    "discusion": "¿Aclara algo que la gente discute?",
    "alguien": "¿Dice a quién mandárselo?",
    "titulo": "¿En el primer segundo se lee qué es y lo que te llevas?",
    "grande": "¿Abre con el producto o una persona, en grande?",
    "vacio": "¿Hay ratos vacíos o con la misma imagen? (resta)",
}
PESOS = {"ensena": 10, "completo": 15, "tabla": 10, "discusion": 12, "alguien": 8, "publico": 15, "duracion": 9, "movimiento": 3, "sin_vacio": 3, "titulo": 8, "grande": 3, "voz": 4}
QUIETO_MAX, LISTA = 1.4, 70


def nota(si, medida, publico=15, pesos=None):
    p = PESOS | (pesos or {})
    v = lambda clave, cumple: p[clave] if cumple else 0
    s, quieto, voz = medida["segundos"], medida["quieto"], medida["voz"]
    dura = 1 if 30 <= s <= 60 else 5 / 9 if s >= 20 else 2 / 9
    aspectos = {
        "guarda": v("ensena", "ensena" in si) + v("completo", "completo" in si) + v("tabla", "tabla" in si),
        "manda": v("discusion", "discusion" in si) + v("alguien", "alguien" in si),
        "publico": min(publico, p["publico"]),
        "aguanta": round(p["duracion"] * dura) + v("movimiento", quieto <= QUIETO_MAX) + v("sin_vacio", "vacio" not in si),
        "arranque": v("titulo", "titulo" in si) + v("grande", "grande" in si) + v("voz", voz),
    }
    falta = [t for t in (  # de lo que más pesa a lo que menos
        "completo" not in si and "un tema completo, no un solo dato",
        "discusion" not in si and "aclarar algo que se discute",
        "ensena" not in si and "enseñar algo útil",
        "tabla" not in si and "una tabla o un orden para guardar",
        s < 30 and f"durar más (son {s:.0f} s)",
        s > 60 and f"durar menos (son {s:.0f} s)",
        "alguien" not in si and "decir a quién mandárselo",
        "titulo" not in si and "decir qué es en el primer segundo",
        not voz and "voz",
        "vacio" in si and "llenar los ratos vacíos",
        quieto > QUIETO_MAX and f"quitar {quieto:.1f} s sin movimiento".replace(".", ","),
        "grande" not in si and "abrir con algo grande") if t]
    return {"total": sum(aspectos.values()), "aspectos": aspectos, "falta": falta}


def medir(video):
    """Diez imágenes por segundo, chicas y en gris: cuánto dura y el rato más largo sin que nada se mueva."""
    ancho, alto, fps = 54, 96, 10
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={ancho}:{alto},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    n = ancho * alto
    if r.returncode or len(r.stdout) < 2 * n:
        raise SystemExit(f"{video}: no se pudo leer. {r.stderr.decode(errors='replace').strip()[-200:]}")
    cuadros = [r.stdout[i:i + n] for i in range(0, len(r.stdout) - n + 1, n)]
    seguido = quieto = 0
    for a, b in zip(cuadros, cuadros[1:]):
        seguido = seguido + 1 if a == b or sum(abs(x - y) for x, y in zip(a, b)) / n < 0.35 else 0
        quieto = max(quieto, seguido)
    return {"segundos": len(cuadros) / fps, "quieto": quieto / fps}


def spearman(a, b):
    """1 es el mismo orden; 0, ninguna relación."""
    rangos = lambda xs: [sum(y < x for y in xs) + (sum(y == x for y in xs) + 1) / 2 for x in xs]
    ra, rb, m = rangos(a), rangos(b), (len(a) + 1) / 2
    arriba = sum((x - m) * (y - m) for x, y in zip(ra, rb))
    abajo = (sum((x - m) ** 2 for x in ra) * sum((y - m) ** 2 for y in rb)) ** 0.5
    return arriba / abajo if abajo else 0.0


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("video", nargs="?", type=Path)
    a.add_argument("--linea")
    a.add_argument("--sin-voz", action="store_true")
    a.add_argument("--marca", type=Path, default=Path("marca/marca.json"))
    a.add_argument("--prueba", type=Path)
    o = a.parse_args()
    ficha = json.loads(o.marca.read_text(encoding="utf-8")) if o.marca.exists() else {}
    conf, archivo = ficha.get("viralidad", {}), o.marca.parent / "viralidad.json"
    piezas = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else {}
    de = lambda p: nota(p["si"], p["medida"], conf.get("publico", {}).get(p["linea"], 15), conf.get("pesos"))

    if o.prueba:
        with open(o.prueba, encoding="utf-8-sig", newline="") as f:
            filas = [x for x in csv.DictReader(f) if piezas.get(x["pieza"], {}).get("si") is not None and int(x["personas"]) > 0]
        if len(filas) < 5:
            raise SystemExit("Hacen falta al menos 5 piezas publicadas y con sus respuestas. Con menos de 15, tampoco cambies los pesos.")
        notas, personas = [de(piezas[x["pieza"]])["total"] for x in filas], [int(x["personas"]) for x in filas]
        for n, x in sorted(zip(notas, filas), key=lambda t: -t[0]):
            print(f"{n:3}  {int(x['personas']):>9,}  {x['pieza']}")
        print(f"\n{len(filas)} piezas. ¿La nota las ordena como el alcance? {spearman(notas, personas):.2f} (1 es perfecto, 0 es nada).")
        if all(x.get("guardados") for x in filas):
            print(f"¿Y como los guardados por persona? {spearman(notas, [int(x['guardados']) / int(x['personas']) for x in filas]):.2f}")
        return
    if not o.video:
        a.error("falta el vídeo")
    nombre, huella = o.video.stem, hashlib.sha256(o.video.read_bytes()).hexdigest()[:16]
    p = piezas.get(nombre)
    if not p or p["huella"] != huella:
        p = {"huella": huella, "linea": o.linea or (p or {}).get("linea") or (ficha.get("lineas") or ["general"])[0], "medida": medir(o.video) | {"voz": not o.sin_voz}, "si": None}
    if o.linea:
        p["linea"] = o.linea
    p["medida"]["voz"] = not o.sin_voz
    piezas[nombre] = p
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps(piezas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    m = p["medida"]
    print(f"{nombre}: {m['segundos']:.1f} s, el rato más quieto {m['quieto']:.1f} s")
    if p["si"] is None:
        print(f"Todavía sin nota. Mira el vídeo o su hoja de contacto entera y pon en {archivo}, en «{nombre}», \"si\": [las que sean sí] ([] si ninguna):")
        print("\n".join(f"  {k}: {q}" for k, q in PREGUNTAS.items()))
        return
    raras = set(p["si"]) - set(PREGUNTAS)
    if raras:
        raise SystemExit(f"Respuestas que no existen: {', '.join(sorted(raras))}")
    r = de(p)
    print(f"Nota: {r['total']}/100 · " + " · ".join(f"{k} {v}" for k, v in r["aspectos"].items()))
    print(("Lista para proponer." if r["total"] >= LISTA else f"Menos de {LISTA}: arréglala o cámbiala antes de proponerla.") + (f" Le falta: {'; '.join(r['falta'][:3])}." if r["falta"] else ""))


if __name__ == "__main__":
    main()
