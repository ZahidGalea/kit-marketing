"""Lo común de los programas que hablan con Meta: la llamada a la Graph API, sin enseñar nunca el token."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = f"https://graph.facebook.com/{os.environ.get('META_VERSION', 'v24.0')}/"


class ErrorDeMeta(Exception):
    pass


def variable(nombre):
    if not os.environ.get(nombre):
        raise SystemExit(f"Falta {nombre} en el entorno. Cómo conseguirla: docs/meta-por-dentro.md")
    return os.environ[nombre]


def cuenta():
    return "act_" + variable("META_CUENTA_PUBLICITARIA").removeprefix("act_")


def pide(ruta, datos=None, token=None, **p):
    """GET, o POST si hay `datos`. Una lista viene entera, con todas sus páginas."""
    cuerpo = urllib.parse.urlencode({k: v if isinstance(v, str) else json.dumps(v) for k, v in datos.items()}).encode() if datos else None
    url, filas = BASE + ruta + ("?" + urllib.parse.urlencode(p) if p else ""), []
    while url:
        r = urllib.request.Request(url, data=cuerpo, headers={"Authorization": "Bearer " + (token or variable("META_TOKEN_SISTEMA"))})
        for intento in range(3):
            try:
                with urllib.request.urlopen(r, timeout=60) as x:
                    d = json.load(x)
                break
            except urllib.error.HTTPError as e:
                try:
                    error = json.loads(e.read()).get("error", {})
                except ValueError:
                    error = {}
                if cuerpo is None and error.get("code") in (4, 17, 32, 613) and intento < 2:
                    time.sleep(60)
                    continue
                raise ErrorDeMeta(f"{ruta}: {error.get('error_user_msg') or error.get('message') or e.code} (código {error.get('code')})") from None
            except urllib.error.URLError as e:
                raise ErrorDeMeta(f"{ruta}: sin conexión ({e.reason})") from None
        if "data" not in d or cuerpo:
            return d
        filas += d["data"]
        url = d.get("paging", {}).get("next")
    return filas


def decimales(moneda):
    """En estas monedas Meta recibe el presupuesto en unidades enteras; en las demás, en centavos."""
    return 1 if moneda in {"CLP", "COP", "CRC", "HUF", "ISK", "IDR", "JPY", "KRW", "PYG", "TWD", "VND"} else 100
