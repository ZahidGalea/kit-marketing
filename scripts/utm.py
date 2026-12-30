#!/usr/bin/env python3
"""Enlaces marcados, siempre con la misma convención (skill `medicion`).

    python3 scripts/utm.py organico instagram reto-04 https://marca.com/oferta [reel]
    python3 scripts/utm.py bio instagram https://marca.com
    python3 scripts/utm.py anuncio enero_nuevos reto-04        lo que va en url_tags, con el enlace limpio
    python3 scripts/utm.py correo vuelve-enero https://marca.com
"""
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SLUG = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")


def _slug(*valores):
    for v in valores:
        if not SLUG.match(v):
            raise SystemExit(f"«{v}» va en minúsculas, con guiones, sin espacios ni acentos.")


def _enlace(destino, **utm):
    p = urlsplit(destino)
    if p.scheme != "https" or not p.netloc:
        raise SystemExit("El destino es una dirección completa, con https://")
    q = parse_qsl(p.query, keep_blank_values=True)
    if any(k.startswith("utm_") for k, _ in q):
        raise SystemExit("El destino ya trae UTM: pásalo limpio.")
    return urlunsplit((p.scheme, p.netloc, p.path or "/", urlencode(q + [(k, v) for k, v in utm.items() if v]), p.fragment))


def organico(red, pieza, destino, formato=None):
    _slug(red, pieza, *([formato] if formato else []))
    return _enlace(destino, utm_source=red, utm_medium="social", utm_campaign=pieza, utm_content=formato)


def correo(envio, destino):
    _slug(envio)
    return _enlace(destino, utm_source="correo", utm_medium="email", utm_campaign=envio)


def tags_de_anuncio(campana, pieza):
    """Meta rellena lo que va entre llaves dobles."""
    _slug(campana, pieza)
    return f"utm_source=meta&utm_medium=paid_social&utm_campaign={campana}&utm_content={pieza}&placement={{{{placement}}}}&site_source_name={{{{site_source_name}}}}"


if __name__ == "__main__":
    ordenes = {"organico": (organico, 3, 4), "bio": (lambda red, d: organico(red, "bio", d), 2, 2), "anuncio": (tags_de_anuncio, 2, 2), "correo": (correo, 2, 2)}
    orden, args = (sys.argv + [""])[1], sys.argv[2:]
    if orden not in ordenes or not ordenes[orden][1] <= len(args) <= ordenes[orden][2]:
        raise SystemExit(__doc__)
    print(ordenes[orden][0](*args))
