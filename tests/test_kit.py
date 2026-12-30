import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
import impacto  # noqa: E402
import piezas_meta  # noqa: E402
import utm  # noqa: E402
import viralidad  # noqa: E402


class Estructura(unittest.TestCase):
    def test_skills_con_nombre_y_descripcion(self):
        skills = sorted(RAIZ.glob("skills/*/SKILL.md"))
        self.assertEqual(len(skills), 9)
        for s in skills:
            t = s.read_text(encoding="utf-8")
            cabeza = t.split("---")[1]
            self.assertIn(f"name: {s.parent.name}\n", cabeza)
            descripcion = re.search(r"description: (.+)", cabeza)[1]
            self.assertLess(len(descripcion), 1024, s)
            self.assertNotIn(": ", descripcion, s)  # rompe el YAML
            self.assertNotIn("@@", t)

    def test_lo_que_se_cita_existe(self):
        for f in [*RAIZ.glob("**/*.md")]:
            for ruta in re.findall(r"\b((?:docs|plantillas|scripts)/[\w./-]+\.(?:md|py|sh|json))", f.read_text(encoding="utf-8")):
                self.assertTrue((RAIZ / ruta).exists(), f"{f.name} cita {ruta}")


class Utm(unittest.TestCase):
    def test_enlaces(self):
        self.assertEqual(utm.organico("instagram", "reto-04", "https://m.com/a?x=1", "reel"), "https://m.com/a?x=1&utm_source=instagram&utm_medium=social&utm_campaign=reto-04&utm_content=reel")
        self.assertIn("placement={{placement}}", utm.tags_de_anuncio("enero_nuevos", "reto-04"))
        for malo in (lambda: utm.organico("instagram", "Reto 4", "https://m.com"), lambda: utm.correo("a", "https://m.com?utm_source=x"), lambda: utm.correo("a", "m.com")):
            self.assertRaises(SystemExit, malo)


class Impacto(unittest.TestCase):
    corte = date(2027, 1, 15)

    def filas(self, antes, despues, n=200, canal="a"):
        return [(self.corte + timedelta(k), canal, n, round(n * (antes if k < 0 else despues))) for k in range(-7, 8)]

    def test_distingue_un_cambio_del_azar(self):
        self.assertEqual(impacto.leer(self.filas(0.10, 0.20), self.corte)["veredicto"], "Subió")
        self.assertEqual(impacto.leer(self.filas(0.20, 0.10), self.corte)["veredicto"], "Bajó")
        self.assertEqual(impacto.leer(self.filas(0.10, 0.11), self.corte)["veredicto"], "No se nota")

    def test_una_mezcla_de_canales_no_pasa_por_mejora(self):
        f = self.filas(0.1, 0.1, 300, "malo") + self.filas(0.5, 0.5, 20, "bueno")
        f = [(d, c, n * 10 if c == "bueno" and d > self.corte else n, s * 10 if c == "bueno" and d > self.corte else s) for d, c, n, s in f]
        self.assertAlmostEqual(impacto.leer(f, self.corte)["cambio"], 0)

    def test_los_dias_dispares_ensanchan_el_margen(self):
        parejo, dispar = self.filas(0.1, 0.1), [(d, c, n, 5 if d.day % 2 else 35) for d, c, n, _ in self.filas(0.1, 0.1)]
        self.assertGreater(impacto.leer(dispar, self.corte)["minimo"], 1.5 * impacto.leer(parejo, self.corte)["minimo"])

    def test_planear(self):
        self.assertAlmostEqual(impacto.planear(10, 2), 3841, delta=80)
        self.assertIsNone(impacto.leer([], self.corte))


class Viralidad(unittest.TestCase):
    def test_nota(self):
        buena = nota = viralidad.nota(["ensena", "completo", "tabla", "discusion", "alguien", "titulo", "grande"], {"segundos": 45, "quieto": 0.5, "voz": True})
        self.assertEqual((nota["total"], nota["falta"]), (100, []))
        floja = viralidad.nota(["vacio"], {"segundos": 12, "quieto": 3, "voz": False}, 5)
        self.assertEqual(floja["total"], 7)
        self.assertGreater(buena["total"], floja["total"])

    def test_spearman(self):
        self.assertAlmostEqual(viralidad.spearman([1, 2, 3], [10, 20, 90]), 1)
        self.assertAlmostEqual(viralidad.spearman([1, 2, 3], [3, 2, 1]), -1)


class Piezas(unittest.TestCase):
    def test_junta_la_misma_pieza_y_pesa_la_curva(self):
        ads = [{"id": "1", "name": "x", "creative": {"url_tags": "utm_content=p"}}, {"id": "2", "name": "y", "creative": {"url_tags": "utm_content=p"}}, {"id": "3", "name": "imagen"}]
        ins = [{"ad_id": i, "spend": "50", "impressions": "1000", "inline_link_clicks": "20", "video_play_actions": [{"value": n}], "video_play_curve_actions": [{"value": [c] * 22}]} for i, n, c in (("1", "300", 40), ("2", "100", 80))]
        p, imagen = piezas_meta.junta(ads, ins, {"p": 10})
        self.assertEqual((p["gasto"], p["costo_por_alta"], p["siguen"][3], p["altas_por_100_clics"], p["confiar"]), (100, 10, 50, 25, "poco"))
        self.assertIsNone(imagen["siguen"])


@unittest.skipUnless(shutil.which("ffmpeg"), "sin ffmpeg")
class Video(unittest.TestCase):
    def hacer(self, carpeta, nombre, imagen, sonido):
        v = f"{carpeta}/{nombre}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", imagen, "-f", "lavfi", "-i", sonido, "-t", "8", "-pix_fmt", "yuv420p", "-c:a", "aac", v], check=True)
        return v

    def test_revisa_y_mide(self):
        import revisar_video
        with tempfile.TemporaryDirectory() as d:
            bien = self.hacer(d, "bien", "testsrc2=s=720x1280:r=25", "sine=f=300,volume=0.9dB,volume=7dB")
            r = revisar_video.revisar(bien)
            self.assertEqual([x for x in r["fallos"] if "volumen" not in x and "pico" not in x], [])
            self.assertTrue(Path(r["hoja"]).stat().st_size > 1000)
            self.assertLess(viralidad.medir(bien)["quieto"], 1)
            mal = self.hacer(d, "mal", "color=c=blue:s=1280x720:r=25", "sine=f=300,volume='if(between(t,3,4),0,1)':eval=frame")
            f = " | ".join(revisar_video.revisar(mal)["fallos"])
            for esperado in ("1280×720", "quieto", "se corta del 3."):
                self.assertIn(esperado, f)
            self.assertGreater(viralidad.medir(mal)["quieto"], 7)


try:
    import openpyxl  # noqa: F401
except ImportError:
    openpyxl = None


@unittest.skipUnless(openpyxl and shutil.which("soffice"), "sin openpyxl o LibreOffice: uv run --with openpyxl python -m unittest discover tests")
class Hoja(unittest.TestCase):
    """Llena la hoja como lo haría una persona, la calcula con LibreOffice y lee los resultados."""

    def test_calcula(self):
        import crear_hoja
        c = crear_hoja.lee_ficha(RAIZ / "plantillas/marca.json")
        metas = {"repiten": 20, "costo_por_nuevo": 5, "ganancia": -10}
        for m in c["metricas"]:
            m["meta"] = metas.get(m["clave"])
        wb = crear_hoja.crear(c, 8)
        h = wb["Día a día"]
        col = {h.cell(5, i).value: i for i in range(10, 1, -1)}
        for n in range(15):
            for nombre, v in (("Clientes que repiten", 10 + n), ("Compran por primera vez", 10), ("Lo que entra", 500), ("Lo que cuesta lo vendido", 200), ("Gasto en anuncios", 100)):
                h.cell(6 + n, col[nombre], v)
        e = wb["Embudo"]
        e["B6"], e["B7"] = 1000, 250
        i = wb["Impacto"]
        for r, d, a, g in ((6, 10, 20, 4), (7, 10, 13, 4), (8, 10, 11, 4)):
            i.cell(r, 1, "x"), i.cell(r, 4, d), i.cell(r, 5, a), i.cell(r, 7, g)
        with tempfile.TemporaryDirectory() as d:
            wb.save(f"{d}/a.xlsx")
            subprocess.run(["soffice", f"-env:UserInstallation=file://{d}/perfil", "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", f"{d}/b", f"{d}/a.xlsx"], check=True, capture_output=True, timeout=180)
            if not Path(f"{d}/b/a.xlsx").exists():
                self.skipTest("LibreOffice está sin Calc: instala libreoffice-calc")
            r = openpyxl.load_workbook(f"{d}/b/a.xlsx", data_only=True)
        for h in r:
            for fila in h.iter_rows(values_only=True):
                for v in fila:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), f"{h.title}: {v}")
        t = {f[0]: f for f in r["Tablero"].iter_rows(min_row=9, max_col=7, values_only=True)}
        self.assertEqual(t["Clientes que repiten"][1:6], (17, 24, 20, 20.5, "Justo"))
        self.assertEqual(r["Tablero"]["C5"].value, 24)
        costo = next(v for k, v in t.items() if k and k.startswith("Lo que cuesta en anuncios"))
        self.assertEqual((costo[2], costo[5]), (10, "No"))
        ganancia = next(v for k, v in t.items() if k and k.startswith("Ganancia"))
        self.assertEqual((ganancia[2], ganancia[5]), (200, "Sí"))
        self.assertEqual(t["Contactos nuevos"][5], "Sin meta")
        self.assertEqual((r["Embudo"]["C7"].value, r["Embudo"]["D7"].value), (25, 25))
        self.assertEqual([r["Impacto"].cell(f, 8).value for f in (6, 7, 8)], ["Subió", "Quizá subió", "No se nota"])


if __name__ == "__main__":
    unittest.main()
