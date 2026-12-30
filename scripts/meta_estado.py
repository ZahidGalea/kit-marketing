#!/usr/bin/env python3
"""Qué hay hoy en Meta: accesos, campañas encendidas y cuánto suman al día. Solo lee.

    python3 scripts/meta_estado.py [--tope 50]

`--tope`, en la moneda de la cuenta: avisa si lo encendido lo pasa. Variables: docs/meta-por-dentro.md, «Las claves».
"""
import os
import sys

from meta import ErrorDeMeta, cuenta, decimales, pide


def main(tope=None):
    c = pide(cuenta(), fields="name,currency,account_status,timezone_name")
    div, mon = decimales(c["currency"]), c["currency"]
    print(f"Cuenta: {c['name']} · {mon} · {c['timezone_name']} · {'activa' if c['account_status'] == 1 else 'OJO: estado ' + str(c['account_status'])}")
    for nombre, campos in (("META_PAGINA_ID", "name"), ("META_INSTAGRAM_ID", "username,followers_count")):
        if not os.environ.get(nombre):
            print(f"{nombre}: falta")
            continue
        try:
            d = pide(os.environ[nombre], fields=campos)
            print(f"{nombre}: bien · {d.get('name') or '@' + d.get('username', '?')}" + (f" · {d['followers_count']} seguidores" if "followers_count" in d else ""))
        except ErrorDeMeta as e:
            print(f"{nombre}: NO se puede leer · {e}")
    total = sin_diario = 0
    campanas = pide(f"{cuenta()}/campaigns", fields="name,objective,daily_budget,lifetime_budget", effective_status='["ACTIVE"]', limit=100)
    conjuntos = pide(f"{cuenta()}/adsets", fields="campaign_id,name,daily_budget,lifetime_budget", effective_status='["ACTIVE"]', limit=200)
    print(f"\nCampañas encendidas: {len(campanas)}")
    for x in campanas:
        suyos = [a for a in conjuntos if a["campaign_id"] == x["id"]]
        al_dia = int(x.get("daily_budget") or 0) or sum(int(a.get("daily_budget") or 0) for a in suyos)
        if not al_dia and suyos:
            sin_diario += 1
        total += al_dia / div
        print(f"  {al_dia / div:>12,.2f} {mon}/día · {len(suyos)} conjuntos · {x['name']}")
    print(f"\nTotal encendido: {total:,.2f} {mon} al día. Un día suelto Meta puede gastar hasta 75 % más.")
    if sin_diario:
        print(f"OJO: {sin_diario} campaña(s) con presupuesto total, no diario: no están en la suma.")
    if tope is not None:
        print("Dentro del tope." if total <= tope else f"PASA DEL TOPE de {tope:,.2f}.")
        return total <= tope
    return True


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and (len(args) != 2 or args[0] != "--tope"):
        raise SystemExit(__doc__)
    try:
        sys.exit(0 if main(float(args[1]) if args else None) else 1)
    except ErrorDeMeta as e:
        raise SystemExit(str(e)) from None
