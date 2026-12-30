#!/usr/bin/env python3
"""Cada anuncio encendido: gasto, clics, dónde se cae la gente y cuánto cuesta cada cliente. Solo lee. Llena «Piezas».

    python3 scripts/piezas_meta.py --desde 2027-01-04 [--hasta 2027-01-10] [--altas altas.csv] [--json]

La pieza sale del `utm_content` del anuncio, y si no lo tiene, de su nombre; la que corre en varios conjuntos sale en una fila.
`altas.csv` viene de tu base, con las columnas `pieza,altas` del MISMO periodo: es lo que dice cuánto cuesta un cliente de verdad.
La curva: de cada 100 que empiezan el vídeo, cuántos siguen en el segundo 1, 3, 5 y 10.
"""
import argparse
import csv
import json
import urllib.parse
from datetime import date

from meta import ErrorDeMeta, cuenta, pide

SEGUNDOS = (1, 3, 5, 10)


def suma(fila, clave):
    return float(fila[clave][0]["value"]) if fila.get(clave) else 0.0


def nombre_de(anuncio):
    tags = dict(urllib.parse.parse_qsl(anuncio.get("creative", {}).get("url_tags", "")))
    return tags.get("utm_content") or anuncio["name"]


def junta(anuncios, insights, altas):
    """Una fila por pieza. Las curvas se juntan pesando por reproducciones."""
    piezas, por_id = {}, {i["ad_id"]: i for i in insights}
    for a in anuncios:
        p = piezas.setdefault(nombre_de(a), {"pieza": nombre_de(a), "ver": a.get("preview_shareable_link"), "anuncios": 0, "gasto": 0.0, "veces": 0, "clics": 0, "_n": 0.0, "_c": [0.0] * len(SEGUNDOS)})
        i = por_id.get(a["id"], {})
        p["anuncios"] += 1
        p["gasto"] += float(i.get("spend", 0))
        p["veces"] += int(i.get("impressions", 0))
        p["clics"] += int(i.get("inline_link_clicks", 0))
        curva, n = (i.get("video_play_curve_actions") or [{}])[0].get("value") or [], suma(i, "video_play_actions")
        if n and len(curva) > max(SEGUNDOS):
            p["_n"] += n
            p["_c"] = [x + n * curva[s] for x, s in zip(p["_c"], SEGUNDOS)]
    for p in piezas.values():
        n, c = p.pop("_n"), p.pop("_c")
        p["siguen"] = {s: round(x / n) for s, x in zip(SEGUNDOS, c)} if n else None
        p["clics_por_100"] = round(100 * p["clics"] / p["veces"], 1) if p["veces"] else None
        p["altas"] = None if altas is None else altas.get(p["pieza"], 0)
        p["costo_por_alta"] = round(p["gasto"] / p["altas"], 2) if p["altas"] else None
        p["altas_por_100_clics"] = round(100 * p["altas"] / p["clics"]) if p["altas"] is not None and p["clics"] else None
        p["confiar"] = None if altas is None else "mucho" if p["altas"] >= 50 else "regular" if p["altas"] >= 15 else "poco"
    return sorted(piezas.values(), key=lambda p: -p["gasto"])


def lee_altas(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = csv.DictReader(f)
        if not {"pieza", "altas"} <= set(filas.fieldnames or []):
            raise SystemExit(f"{ruta}: hacen falta las columnas «pieza» y «altas».")
        r = {}
        for x in filas:
            r[x["pieza"]] = r.get(x["pieza"], 0) + int(x["altas"])
        return r


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--desde", required=True, type=date.fromisoformat)
    a.add_argument("--hasta", default=date.today(), type=date.fromisoformat)
    a.add_argument("--altas")
    a.add_argument("--json", action="store_true")
    o = a.parse_args()
    altas = lee_altas(o.altas) if o.altas else None
    anuncios = pide(f"{cuenta()}/ads", limit=60, effective_status='["ACTIVE"]', fields="id,name,preview_shareable_link,creative{url_tags}")
    insights = pide(f"{cuenta()}/insights", level="ad", limit=100, time_range=json.dumps({"since": str(o.desde), "until": str(o.hasta)}),
                    fields="ad_id,spend,impressions,inline_link_clicks,video_play_actions,video_play_curve_actions")
    filas = junta(anuncios, insights, altas)
    if o.json:
        print(json.dumps(filas, ensure_ascii=False, indent=1))
        return
    print("\t".join(["pieza", "gasto", "altas", "costo por alta", "s1", "s3", "s5", "s10", "clics por 100", "altas por 100 clics", "confiar"]))
    for p in filas:
        v = [p["pieza"], f"{p['gasto']:.2f}", p["altas"], p["costo_por_alta"], *((p["siguen"] or {}).get(s) for s in SEGUNDOS), p["clics_por_100"], p["altas_por_100_clics"], p["confiar"]]
        print("\t".join("—" if x is None else str(x) for x in v))
    huerfanas = sorted(set(altas or {}) - {p["pieza"] for p in filas})
    if huerfanas:
        print(f"\nCon altas y sin anuncio encendido: {', '.join(huerfanas)}")


if __name__ == "__main__":
    try:
        main()
    except ErrorDeMeta as e:
        raise SystemExit(str(e)) from None
