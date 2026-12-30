#!/usr/bin/env python3
"""Convierte una publicación de Instagram en anuncio, en su propio conjunto y con una parte fija del presupuesto.

    python3 scripts/reel_a_anuncio.py --modelo <conjunto> --post <id> --nombre "…" --destino https://… --campana slug --pieza slug --maximo 10 [--boton LEARN_MORE] [--crear]

Sin `--crear` solo lee y enseña lo que haría. Con `--crear`, el conjunto, la creatividad y el anuncio nacen en PAUSA: encender es aparte y con el sí del dueño.
El conjunto copia del modelo (uno que ya funciona) el público, la conversión y las reglas de valor. `--maximo` va en la moneda de la cuenta y al día; sirve si la
campaña tiene presupuesto propio (CBO): el gasto total no cambia. Lo creado queda en `anuncios-<pieza>.json`: si se corta, se repite el comando y no duplica.
"""
import argparse
import json
import os
from pathlib import Path

from meta import ErrorDeMeta, cuenta, decimales, pide, variable
from utm import SLUG, tags_de_anuncio

COPIA = ("targeting", "promoted_object", "optimization_goal", "billing_event", "bid_strategy", "destination_type", "attribution_spec", "value_rule_set_id")


def promocionado(p):
    """Meta devuelve campos que no acepta al crear: con una conversión personalizada basta su id."""
    return {"custom_conversion_id": p["custom_conversion_id"]} if p.get("custom_conversion_id") else p


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ("modelo", "post", "nombre", "destino", "campana", "pieza"):
        a.add_argument("--" + x, required=True)
    a.add_argument("--maximo", required=True, type=float)
    a.add_argument("--boton", default="LEARN_MORE")
    a.add_argument("--crear", action="store_true")
    o = a.parse_args()
    if not o.destino.startswith("https://") or "utm_" in o.destino:
        raise SystemExit("--destino es la dirección limpia, con https:// y sin UTM.")
    if o.maximo <= 0:
        raise SystemExit("--maximo tiene que ser mayor que cero.")
    if not SLUG.match(o.pieza):  # también es el nombre del archivo de estado
        raise SystemExit("--pieza va en minúsculas, con guiones, sin espacios ni acentos.")
    tags = tags_de_anuncio(o.campana, o.pieza)
    div = decimales(pide(cuenta(), fields="currency")["currency"])
    m = pide(o.modelo, fields="name,campaign_id,campaign{name,daily_budget}," + ",".join(COPIA))
    if not m["campaign"].get("daily_budget"):
        raise SystemExit("La campaña del modelo no tiene presupuesto diario propio (CBO): aquí un conjunto nuevo sumaría gasto. Créalo a mano con su presupuesto.")
    if o.maximo * div > int(m["campaign"]["daily_budget"]):
        raise SystemExit("--maximo pasa del presupuesto diario de la campaña.")
    conjunto = {k: m[k] for k in COPIA if k in m} | {"name": o.nombre, "campaign_id": m["campaign_id"], "status": "PAUSED", "daily_spend_cap": str(round(o.maximo * div))}
    conjunto.pop("bid_strategy", None)  # la manda la campaña
    if "promoted_object" in conjunto:
        conjunto["promoted_object"] = promocionado(conjunto["promoted_object"])
    creativo = {"name": o.nombre, "source_instagram_media_id": o.post, "instagram_user_id": variable("META_INSTAGRAM_ID"), "object_id": variable("META_PAGINA_ID"),
                "call_to_action": {"type": o.boton, "value": {"link": o.destino}}, "url_tags": tags}
    post = pide(o.post, fields="caption,permalink")
    print(f"Publicación: {post.get('permalink')} · {(post.get('caption') or '').splitlines()[:1]}")
    print(f"Campaña: {m['campaign']['name']} · copia de «{m['name']}» · máximo {o.maximo} al día\nEnlace: {o.destino}?{tags}")
    if not o.crear:
        print("\nNo se creó nada. Con el sí del dueño, repite con --crear.")
        return
    ruta = Path(f"anuncios-{o.pieza}.json")
    hecho = json.loads(ruta.read_text()) if ruta.exists() else {"post": o.post, "modelo": o.modelo}
    if (hecho["post"], hecho["modelo"]) != (o.post, o.modelo):
        raise SystemExit(f"{ruta} es de otra publicación o de otro modelo. Usa otro --pieza.")

    def crea(clave, donde, datos):
        if clave not in hecho:
            hecho[clave] = pide(f"{cuenta()}/{donde}", datos)["id"]
            provisional = ruta.with_suffix(".tmp")
            provisional.write_text(json.dumps(hecho, indent=2) + "\n")
            os.replace(provisional, ruta)
        return hecho[clave]

    c = crea("conjunto", "adsets", conjunto)
    k = crea("creativo", "adcreatives", creativo)
    crea("anuncio", "ads", {"name": f"{o.pieza} · {o.nombre}", "adset_id": c, "status": "PAUSED", "creative": {"creative_id": k}})
    n = pide(c, fields="status,daily_spend_cap," + ",".join(COPIA))
    distinto = [x for x in COPIA if x not in ("bid_strategy", "promoted_object") and n.get(x) != m.get(x)]
    if promocionado(n.get("promoted_object") or {}) != promocionado(m.get("promoted_object") or {}):
        distinto.append("promoted_object")
    print(f"\nCreado en pausa: {ruta}. Distinto del modelo: {', '.join(distinto) or 'nada'}.")
    print("Antes de encender: míralo en Ads Manager (vista previa y «Mejoras de Advantage+»), anótalo en marca/anuncios.md y pide el sí.")


if __name__ == "__main__":
    try:
        main()
    except ErrorDeMeta as e:
        raise SystemExit(str(e)) from None
