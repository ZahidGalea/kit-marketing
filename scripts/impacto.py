#!/usr/bin/env python3
"""¿Un cambio movió algo o fue azar? Y cuánta gente hace falta para saberlo.

    python3 scripts/impacto.py leer datos.csv --cambio 2027-01-15 [--dias 7]
    python3 scripts/impacto.py planear --base 10 --minimo 2 --por-dia 80

`datos.csv`: `dia,personas,logran` y, si se tiene, `canal`. Cada fila son las personas que EMPEZARON ese día y cuántas dieron el paso en su plazo; las que aún no lo cumplen no
se ponen. Si el plazo es de N días, deja también fuera a quien empezó en los N días antes del cambio: vivió parte de él.

Compara los días de antes con los de después, sin el día del cambio y canal por canal, con el peso que tenía cada uno antes: así una campaña nueva no pasa por mejora. El margen
se ensancha con lo que un día se diferencia de otro. Dice que algo cambió en esas fechas, no cuál de los cambios fue.
"""
import argparse
import csv
from collections import defaultdict
from datetime import date
from math import ceil, sqrt

Z = 2.8  # 95 % de confianza y 80 % de probabilidad de ver una diferencia de ese tamaño
PISTA = 0.72  # a partir de aquí (unos 2 errores), «quizá»; los mismos cortes que la pestaña «Impacto»


def leer(filas, cambio, dias=7):
    """filas: (día, canal, personas, logran)."""
    grupo = [defaultdict(lambda: [0, 0]) for _ in range(2)]
    por_dia = [defaultdict(lambda: [0, 0]) for _ in range(2)]
    for dia, canal, n, s in filas:
        k = (dia - cambio).days
        if k == 0 or abs(k) > dias:
            continue
        for g in (grupo[k > 0][canal], por_dia[k > 0][dia]):
            g[0] += n
            g[1] += s
    antes, despues = grupo
    canales = [c for c in antes if antes[c][0] >= 10 and despues[c][0] >= 10]
    if not canales or min(len(x) for x in por_dia) < 2:
        return None
    peso, dif, var, base = sum(antes[c][0] for c in canales), 0, 0, 0
    for c in canales:
        (n1, s1), (n2, s2) = antes[c], despues[c]
        w, p = n1 / peso, (s1 + s2) / (n1 + n2)
        dif, base, var = dif + w * (s2 / n2 - s1 / n1), base + w * s1 / n1, var + w * w * p * (1 - p) * (1 / n1 + 1 / n2)
    chi = gl = 0
    for g in por_dia:
        n, s = (sum(x[i] for x in g.values()) for i in (0, 1))
        if 0 < s < n:
            t = s / n
            chi, gl = chi + sum((b - a * t) ** 2 / (a * t * (1 - t)) for a, b in g.values() if a), gl + len(g) - 1
    ruido = max(1, chi / gl) if gl else 1
    minimo = Z * sqrt(var * ruido)
    if not minimo:
        return None
    veredicto = ("Subió" if dif > 0 else "Bajó") if abs(dif) >= minimo else ("Quizá subió" if dif > 0 else "Quizá bajó") if abs(dif) >= PISTA * minimo else "No se nota"
    return {"antes": 100 * base, "despues": 100 * (base + dif), "cambio": 100 * dif, "minimo": 100 * minimo, "ruido": ruido, "veredicto": veredicto,
            "personas": (sum(x[0] for x in antes.values()), sum(x[0] for x in despues.values())), "dias": tuple(len(x) for x in por_dia), "canales": len(canales)}


def planear(base, minimo):
    """Personas por lado para notar un cambio de `minimo` puntos desde `base` (de cada 100)."""
    p, d = base / 100, minimo / 100
    if not 0 < p < 1 or not 0 < d or p + d >= 1:
        raise SystemExit("La base va entre 0 y 100, y el mínimo, en puntos, sin pasar juntos de 100.")
    return ceil(Z ** 2 * (p * (1 - p) + (p + d) * (1 - p - d)) / d ** 2)


def lee_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = csv.DictReader(f)
        if not {"dia", "personas", "logran"} <= set(filas.fieldnames or []):
            raise SystemExit(f"{ruta}: hacen falta las columnas «dia», «personas» y «logran».")
        r = [(date.fromisoformat(x["dia"]), x.get("canal") or "todos", int(x["personas"]), int(x["logran"])) for x in filas]
    if any(s > n or s < 0 for _, _, n, s in r):
        raise SystemExit("Hay un día en que logran más personas de las que empezaron.")
    return r


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="orden", required=True)
    x = s.add_parser("leer")
    x.add_argument("csv")
    x.add_argument("--cambio", required=True, type=date.fromisoformat)
    x.add_argument("--dias", type=int, default=7)
    x = s.add_parser("planear")
    for n in ("base", "minimo", "por-dia"):
        x.add_argument("--" + n, type=float, required=True)
    o = a.parse_args()
    if o.orden == "planear":
        n = planear(o.base, o.minimo)
        print(f"Hacen falta {n:,} personas por lado. Con {o.por_dia:g} al día repartidas en dos, {ceil(2 * n / o.por_dia)} días. Con lo que varía un día de otro, algo más.")
    else:
        r = leer(lee_csv(o.csv), o.cambio, o.dias)
        if not r:
            raise SystemExit("Faltan datos: al menos dos días y diez personas por lado en un mismo canal, y que alguien dé el paso.")
        print(f"Antes {r['antes']:.1f} → después {r['despues']:.1f} de cada 100 ({r['cambio']:+.1f}). Lo mínimo que se notaría: {r['minimo']:.1f}. {r['veredicto']}.")
        print(f"{r['personas'][0]} personas antes y {r['personas'][1]} después, en {r['dias'][0]} y {r['dias'][1]} días. Un día varía de otro {r['ruido']:.1f} veces lo que da el azar.")
