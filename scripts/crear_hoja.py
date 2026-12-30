#!/usr/bin/env python3
"""Crea la hoja de control de marketing (.xlsx) desde la ficha de la marca.

    uv run --with openpyxl python scripts/crear_hoja.py marca/marca.json control.xlsx [--semanas 52]

Se sube una vez a Google Sheets y desde ahí manda la de Google: no se vuelve a generar. Cómo es por dentro: docs/hoja-por-dentro.md.
"""
import json
import re
import sys
from datetime import date, timedelta

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

F, TINTA, GRIS, LINEA, AZUL, AMARILLO = "Arial", "24211F", "6F6A66", "E4DFDA", "1D4ED8", "FFF6D6"
BORDE = Border(bottom=Side(style="thin", color=LINEA))
FORMATO = {"numero": "#,##0", "porcentaje": "0.0%"}
VERDE, ROJO, OCRE = ("DDF3E4", "14663A"), ("FBE0DE", "9B1C1C"), ("FDF0CF", "7A5200")
DIAS = 400


def lee_ficha(ruta):
    with open(ruta, encoding="utf-8") as f:
        c = json.load(f)
    claves = [m["clave"] for m in c["metricas"]]
    if len(set(claves)) != len(claves):
        raise SystemExit("Hay métricas con la misma clave en la ficha.")
    if c["numero_que_manda"] not in claves:
        raise SystemExit(f"numero_que_manda «{c['numero_que_manda']}» no está en metricas.")
    for m in c["metricas"]:
        for otra in re.findall(r"\{(\w+)\}", m.get("formula") or ""):
            if otra not in claves:
                raise SystemExit(f"La fórmula de «{m['clave']}» usa «{otra}», que no existe.")
        if m["tipo"] not in ("numero", "dinero", "porcentaje"):
            raise SystemExit(f"Tipo desconocido en «{m['clave']}»: {m['tipo']}")
    if all(m.get("formula") for m in c["metricas"]):
        raise SystemExit("Hace falta al menos una métrica que se escriba a mano.")
    if date.fromisoformat(c["primera_semana"]).weekday() != 0:
        raise SystemExit("primera_semana tiene que ser un lunes.")
    if not c["lineas"] or not c["canales"] or len(c["embudo"]) < 2:
        raise SystemExit("La ficha necesita al menos una línea, un canal y dos pasos de embudo.")
    return c


class Libro:
    def __init__(self, ficha):
        self.c, self.wb, self.color = ficha, Workbook(), ficha.get("color", "1F4E5F")
        self.wb.remove(self.wb.active)

    def formato(self, m):
        return f'#,##0.00" {self.c["moneda"]}"' if m["tipo"] == "dinero" else FORMATO[m["tipo"]]

    def hoja(self, nombre, titulo, bajada, anchos):
        h = self.wb.create_sheet(nombre)
        h.sheet_view.showGridLines = False
        h.sheet_properties.tabColor = self.color
        for i, a in enumerate(anchos, 1):
            h.column_dimensions[L(i)].width = a
        h["A1"], h["A2"] = titulo, bajada
        h["A1"].font = Font(name=F, size=16, bold=True, color=self.color)
        h["A2"].font = Font(name=F, size=10, color=GRIS)
        h.row_dimensions[1].height = 26
        return h

    def cabeza(self, h, fila, nombres, desde=1):
        for i, n in enumerate(nombres, desde):
            x = h.cell(fila, i, n)
            x.font, x.fill = Font(name=F, size=10, bold=True, color="FFFFFF"), PatternFill("solid", fgColor=self.color)
            x.alignment = Alignment(wrap_text=True, vertical="center")
        h.row_dimensions[fila].height = 60 if any(len(str(c.value or "")) > 40 for c in h[fila]) else 44

    def seccion(self, h, fila, texto, bajada=None):
        h.cell(fila, 1, texto).font = Font(name=F, size=12, bold=True, color=self.color)
        if bajada:
            h.cell(fila + 1, 1, bajada).font = Font(name=F, size=10, color=GRIS)

    def tabla(self, h, fila, nombres, filas, vacias=0):
        """Cabecera, filas de contenido y filas vacías ya con formato. Devuelve la primera fila libre."""
        self.cabeza(h, fila, nombres)
        for r, valores in enumerate(list(filas) + [[]] * vacias, fila + 1):
            for col in range(1, len(nombres) + 1):
                pinta(h.cell(r, col, valores[col - 1] if col <= len(valores) else None))
        return fila + 1 + len(filas) + vacias


def pinta(x, formato=None, dato=False, negrita=False):
    x.font = Font(name=F, size=10, bold=negrita, color=AZUL if dato else TINTA)
    x.border, x.alignment = BORDE, Alignment(wrap_text=True, vertical="center")
    if formato:
        x.number_format = formato


def lista(h, rango, opciones):
    v = DataValidation(type="list", formula1='"' + ",".join(opciones) + '"', allow_blank=True)
    h.add_data_validation(v)
    v.add(rango)


def semaforo(h, rango, colores):
    primera = rango.split(":")[0]
    for texto, (fondo, letra) in colores.items():
        h.conditional_formatting.add(rango, FormulaRule(formula=[f'{primera}="{texto}"'], fill=PatternFill("solid", bgColor=fondo), font=Font(color=letra, bold=True)))


def formula(m, columna, fila):
    """La fórmula de una métrica calculada, vacía mientras falte un dato o se divida entre cero."""
    claves = dict.fromkeys(re.findall(r"\{(\w+)\}", m["formula"]))
    vacio = ",".join(f'{columna[k]}{fila}=""' for k in claves)
    cuenta = re.sub(r"\{(\w+)\}", lambda x: f"{columna[x[1]]}{fila}", m["formula"])
    return f'=IF(OR({vacio}),"",IFERROR({cuenta},""))'


def llegamos(paso, meta, menos):
    """«Sí» con 5 % de margen, «Justo» si la alcanza, «Casi» a menos de 10 %. En un costo, menos es mejor. Vale con metas negativas."""
    dif = f"({meta}-{paso})" if menos else f"({paso}-{meta})"
    return f'=IF({meta}="","Sin meta",IF({paso}="","",IF({dif}>=0.05*ABS({meta}),"Sí",IF({dif}>=-0.005*ABS({meta}),"Justo",IF({dif}>=-0.1*ABS({meta}),"Casi","No")))))'


def crear(c, semanas=52):
    b, M = Libro(c), c["metricas"]
    manda = next(m for m in M if m["clave"] == c["numero_que_manda"])
    inicio, fin = date.fromisoformat(c["primera_semana"]), date.fromisoformat(c["fecha_meta"])
    # En «Día a día»: A el día, después un bloque de 7 días, otro del día y la nota.
    col7 = {m["clave"]: L(2 + i) for i, m in enumerate(M)}
    col1 = {m["clave"]: L(2 + len(M) + i) for i, m in enumerate(M)}
    ancla = col7[manda["clave"] if not manda.get("formula") else next(m["clave"] for m in M if not m.get("formula"))]

    # Tablero
    h = b.hoja("Tablero", f"{c['marca']} · Control de marketing", None, [44, 14, 16, 16, 18, 13, 60])
    ultimo = f"SUMPRODUCT(MAX(('Día a día'!{ancla}6:{ancla}{5 + DIAS}<>\"\")*'Día a día'!A6:A{5 + DIAS}))"
    h["A2"] = "Último día completo"
    h["B2"] = f'=IF({ultimo}=0,"",{ultimo})'
    h["B2"].number_format, h["B2"].font = "dd/mm/yyyy", Font(name=F, size=10, color=GRIS)
    h["C2"], h["D2"] = "Fecha de la meta", fin
    h["C2"].font, h["D2"].font, h["D2"].number_format = Font(name=F, size=10, color=GRIS), Font(name=F, size=10, color=AZUL), "dd/mm/yyyy"
    b.cabeza(h, 4, ["EL NÚMERO QUE MANDA", "Hace 7 días", "Hoy", "Meta", "Al paso de hoy", "¿Llegamos?"])
    h["A6"] = c["frase_del_numero"]
    h["A6"].font = Font(name=F, size=10, color=GRIS)
    b.cabeza(h, 8, ["Indicador", "Hace 7 días", "Hoy (últimos 7 días)", "Meta", "Al paso de hoy", "¿Llegamos?", "De dónde sale la meta"])
    r, grupo = 9, None
    for m in M:
        if m["grupo"] != grupo:
            grupo = m["grupo"]
            h.cell(r, 1, grupo).font = Font(name=F, size=11, bold=True, color=b.color)
            r += 1
        busca = lambda dias: f"INDEX('Día a día'!{col7[m['clave']]}6:{col7[m['clave']]}{5 + DIAS},MATCH($B$2{dias},'Día a día'!A6:A{5 + DIAS},0))"
        valores = [m["nombre"]] + [f'=IFERROR(IF({busca(d)}="","",{busca(d)}),"")' for d in ("-7", "")]
        valores += [m.get("meta"), f'=IF(OR(B{r}="",C{r}=""),C{r},(B{r}+C{r})/2)', llegamos(f"E{r}", f"D{r}", m.get("mejor") == "menos"), m.get("porque")]
        for i, v in enumerate(valores, 1):
            pinta(h.cell(r, i, v), b.formato(m) if 2 <= i <= 5 else None, dato=i == 4)
        if m is manda:
            for i in range(1, 7):
                x = h.cell(5, i, f"={L(i)}{r}" if i != 4 else f'=IF(D{r}="","",D{r})')
                pinta(x, b.formato(m) if 2 <= i <= 5 else None, negrita=True)
                x.font, x.fill = Font(name=F, size=15, bold=True, color=TINTA), PatternFill("solid", fgColor=AMARILLO)
            h.row_dimensions[5].height = 34
        r += 1
    h.cell(r + 1, 1, "«Al paso de hoy» supone que todo sigue como en las dos últimas semanas. «Justo» es llegar sin margen. «Casi» es quedar a menos de 10 % de la meta.").font = Font(name=F, size=9, color=GRIS)
    for rango in ("F5:F5", f"F9:F{r}"):
        semaforo(h, rango, {"Sí": VERDE, "No": ROJO, "Justo": OCRE, "Casi": OCRE})

    # Embudo
    h = b.hoja("Embudo", "El embudo: de dónde vienen y hasta dónde llegan", "Solo se escriben los conteos (en azul). Di hasta qué día llega el dato, y que quien llegó ayer aún puede avanzar.", [34] + [17] * 9)
    pasos, canales = c["embudo"], c["canales"]
    b.seccion(h, 4, "1. Todos juntos")
    b.cabeza(h, 5, ["Paso", "Personas", "De cada 100 que entran", "De cada 100 del paso anterior", "Cuántos quedan"])
    for i, p in enumerate(pasos):
        r = 6 + i
        for j, v in enumerate([p, None, f'=IF(OR(B{r}="",B$6=""),"",IFERROR(100*B{r}/B$6,""))', None if not i else f'=IF(OR(B{r}="",B{r - 1}=""),"",IFERROR(100*B{r}/B{r - 1},""))',
                               f'=IF(OR(B{r}="",B$6=""),"",IFERROR(REPT("█",ROUND(20*B{r}/B$6,0)),""))'], 1):
            pinta(h.cell(r, j, v), "0.0" if j in (3, 4) else "#,##0", dato=j == 2)
    t = 8 + len(pasos)
    b.seccion(h, t, "2. Quién llega a cada paso, por canal")
    b.cabeza(h, t + 1, ["Paso"] + canales + ["Todos"])
    for i, p in enumerate(pasos):
        r = t + 2 + i
        pinta(h.cell(r, 1, p))
        for j in range(len(canales)):
            pinta(h.cell(r, 2 + j), "#,##0", dato=True)
        zona = f"B{r}:{L(1 + len(canales))}{r}"
        pinta(h.cell(r, 2 + len(canales), f'=IF(COUNT({zona})=0,"",SUM({zona}))'), "#,##0")
    q = t + 4 + len(pasos)
    b.seccion(h, q, "3. Qué tan bueno es cada canal")
    b.cabeza(h, q + 1, ["Canal", "De cada 100 que empiezan, terminan", f"Nos han dejado, {c['moneda']}", f"Costó, {c['moneda']}", "Por cada 1 que costó, volvió", "Qué nos dice"])
    for j, canal in enumerate(canales):
        r, k = q + 2 + j, L(2 + j)
        for i, v in enumerate([canal, f'=IF(OR({k}{t + 2}="",{k}{t + 1 + len(pasos)}=""),"",IFERROR(100*{k}{t + 1 + len(pasos)}/{k}{t + 2},""))', None, None, f'=IF(OR(C{r}="",D{r}=""),"",IFERROR(C{r}/D{r},""))', None], 1):
            pinta(h.cell(r, i, v), {2: "0.0", 3: "#,##0.00", 4: "#,##0.00", 5: "0.00"}.get(i), dato=i in (3, 4))

    # Impacto
    h = b.hoja("Impacto", "Impacto: ¿lo que cambiamos movió algo?", "Al publicar un cambio se anota el paso que busca mover y cómo estaba. «Lo mínimo que se notaría» sale de scripts/impacto.py.", [44, 13, 36, 14, 14, 11, 15, 16, 15, 44])
    b.tabla(h, 5, ["Qué cambió", "Salió", "Paso que quería mover", "Antes, de cada 100", "Después, de cada 100", "Cambio", "Lo mínimo que se notaría", "Veredicto", "Se lee completo", "Nota"], [], 40)
    for r in range(6, 46):
        h.cell(r, 6, f'=IF(OR(D{r}="",E{r}=""),"",E{r}-D{r})').number_format = "+0.0;-0.0;0.0"
        h.cell(r, 8, f'=IF(A{r}="","",IF(OR(D{r}="",E{r}="",G{r}=""),"Esperando",IF(ABS(F{r})>=G{r},IF(F{r}>0,"Subió","Bajó"),IF(ABS(F{r})>=0.72*G{r},IF(F{r}>0,"Quizá subió","Quizá bajó"),"No se nota"))))')
        for i in (4, 5, 7):
            pinta(h.cell(r, i), "0.0", dato=True)
    semaforo(h, "H6:H45", {"Subió": VERDE, "Bajó": ROJO, "Quizá subió": OCRE, "Quizá bajó": OCRE})

    # Mediciones
    h = b.hoja("Mediciones", "Mediciones: lo que hay que volver a mirar", "Todo lo que se publicó y tiene fecha para ver si sirvió. Se mira cada mañana.", [14, 46, 40, 44, 13, 44, 34])
    cab = ["Cuándo", "Qué se mira", "Cómo estaba", "Qué se decide", "Estado", "Qué salió", "De dónde sale"]
    b.seccion(h, 4, "1. Por leer")
    s = b.tabla(h, 5, cab, [], 25)
    lista(h, f"E6:E{s - 1}", ["Por leer", "Leída", "Cancelada"])
    b.seccion(h, s + 1, "2. Ya leídas")
    b.tabla(h, s + 2, cab, [], 40)

    # Por línea
    h = b.hoja("Por línea", "Cada línea por su lado", "Cada una se compara consigo misma. La semana más nueva va primero.", [16, 28, 16, 14, 18, 16, 14, 16, 44])
    b.seccion(h, 4, "Campañas encendidas")
    s = b.tabla(h, 5, ["Línea", "Campaña", "Al día", "Piezas", "Desde", "Qué le pide a Meta"], [[x] for x in c["lineas"]], 6)
    b.seccion(h, s + 1, "Semana por semana")
    i0 = s + 3
    b.tabla(h, s + 2, ["Semana (lunes)", "Línea", "Gasto en anuncios", "Clientes nuevos", "De esos, por anuncio", "Costo por cada nuevo", "Repiten", "Lo que entra", "Qué pasó"], [], 80)
    for r in range(i0, i0 + 80):
        h.cell(r, 6, f'=IF(OR(C{r}="",D{r}=""),"",IFERROR(C{r}/D{r},""))')
        h.cell(r, 1).number_format = "dd/mm/yyyy"
        for i in (3, 6, 8):
            h.cell(r, i).number_format = "#,##0.00"
    lista(h, f"B{i0}:B{i0 + 79}", [x.replace(",", " ") for x in c["lineas"]])

    # Día a día
    h = b.hoja("Día a día", "Día a día", "Cada mañana, la fila del día que terminó. Azul: dato. Negro: se calcula. Personas distintas no se suman: los 7 días se cuentan juntos.", [13] + [14] * (2 * len(M)) + [50])
    for i, texto in ((2, "Los últimos 7 días"), (2 + len(M), "Ese día")):
        h.cell(4, i, texto).font = Font(name=F, size=11, bold=True, color=b.color)
    b.cabeza(h, 5, ["Día"] + [m["nombre"] for m in M] * 2 + ["Qué pasó"])
    for n in range(DIAS):
        r = 6 + n
        x = h.cell(r, 1, inicio + timedelta(n))
        pinta(x, "dd/mm/yyyy")
        for cols in (col7, col1):
            for m in M:
                x = h[f"{cols[m['clave']]}{r}"]
                if m.get("formula"):
                    x.value = formula(m, cols, r)
                pinta(x, b.formato(m), dato=not m.get("formula"))
        pinta(h.cell(r, 2 + 2 * len(M)))
    h.freeze_panes = "B6"

    # Semanas
    h = b.hoja("Semanas", "Los números, semana por semana", "De lunes a domingo. Cada lunes se cierra la anterior. Una celda vacía es «no se sabe», nunca cero.", [15, 12] + [14] * len(M) + [44])
    col = {m["clave"]: L(3 + i) for i, m in enumerate(M)}
    b.cabeza(h, 4, ["Semana (lunes)", "Estado"] + [m["nombre"] for m in M] + ["Qué pasó"])
    for n in range(semanas):
        r = 5 + n
        pinta(h.cell(r, 1, inicio + timedelta(7 * n)), "dd/mm/yyyy")
        pinta(h.cell(r, 2))
        for m in M:
            x = h[f"{col[m['clave']]}{r}"]
            if m.get("formula"):
                x.value = formula(m, col, r)
            pinta(x, b.formato(m), dato=not m.get("formula"))
        pinta(h.cell(r, 3 + len(M)))
    lista(h, f"B5:B{4 + semanas}", ["En curso", "Cerrada"])
    h.freeze_panes = "C5"

    # Plan
    h = b.hoja("Plan", "El plan", "Arriba, lo que espera por ti. Después, lo que vamos a hacer, lo que estamos probando y lo que ya se decidió.", [18, 48, 38, 15, 48, 44, 16, 36])
    b.seccion(h, 4, "Espera tu decisión")
    s = b.tabla(h, 5, ["Fecha", "Decisión", "Para cuándo", "Estado", "Lo que hay que saber", "Tu respuesta"], [
        [None, "¿Apruebas el número que manda y su meta?", "Antes de producir", "Espera", manda["nombre"] + ". " + c["frase_del_numero"]],
        [None, "¿Cuál es el tope de gasto diario, sumando todas las campañas?", "Antes de gastar", "Espera", "Subirlo después también lo decides tú."]], 8)
    lista(h, f"D6:D{s - 1}", ["Espera", "Tomada"])
    b.seccion(h, s + 1, "Lo que vamos a hacer")
    i0 = s + 3
    s = b.tabla(h, s + 2, ["Cuándo", "Qué", "Para qué", "Estado", "Qué falta"], [
        ["Semana 1", "Guardar de dónde llega cada cliente", "Saber qué canal trae a quien se queda", "Por hacer"],
        ["Semana 2", "Hablar con cinco a diez clientes", "Saber por qué compran y por qué se van", "Por hacer"],
        ["Semana 3", "Aprobar la estrategia de una página", "No volver a ir adelante y atrás", "Por hacer"]], 20)
    lista(h, f"D{i0}:D{s - 1}", ["Por hacer", "En marcha", "Hecho", "En pausa", "Idea"])
    b.seccion(h, s + 1, "Lo que estamos probando", "Si resulta cierto, se vuelve una meta. Si no, se anota en «Qué funciona».")
    i0 = s + 4
    s = b.tabla(h, s + 3, ["Se lee", "Lo que creemos", "Cómo lo probamos", "Estado", "Es cierto si", "Qué sabemos hoy", "Línea", "Qué decidimos"], [
        [None, "Un tema completo, de 30 a 60 segundos, se guarda más que un dato suelto", "Tres piezas de cada tipo", "Por probar", "Se guarda el doble por cada mil personas", "Pasó en otra marca"],
        [None, "Decir qué es desde el primer segundo trae más clientes que despertar curiosidad", "Dos anuncios con el mismo cuerpo y otra apertura", "Por probar", "Cuesta 30 % menos cada cliente", "Pasó en otra marca"]], 15)
    lista(h, f"D{i0}:D{s - 1}", ["Por probar", "En prueba", "Cierta", "Falsa"])
    b.seccion(h, s + 1, "Lo que ya se decidió", "No se vuelve a discutir, salvo que lo pidas tú.")
    b.tabla(h, s + 3, ["Fecha", "Decisión", "Quién", "Estado", "Lo que hay que saber"], [], 60)

    # Contenido
    h = b.hoja("Contenido", "Contenido", "Marca en «¿Sale?»: Sí, No o Cambiar. Lo que no diga Sí, no se agenda.", [13, 14, 11, 34, 36, 16, 20, 50, 22, 13, 13, 13, 12, 12, 12, 14, 14, 11, 11, 11, 11, 11, 36])
    n = 300
    h["A3"] = f'="Por revisar: "&(COUNTA(H5:H{4 + n})-COUNTIF(C5:C{4 + n},"Sí")-COUNTIF(C5:C{4 + n},"No")-COUNTIF(C5:C{4 + n},"Cambiar"))&" · Salen: "&COUNTIF(C5:C{4 + n},"Sí")&" · No salen: "&COUNTIF(C5:C{4 + n},"No")&" · Por cambiar: "&COUNTIF(C5:C{4 + n},"Cambiar")'
    h["A3"].font = Font(name=F, size=10, bold=True, color=TINTA)
    b.tabla(h, 4, ["Día", f"Hora ({c['zona_horaria']})", "¿Sale?", "Enlace para verla", "Tu comentario", "Línea", "Serie", "El texto que sale", "Palabra clave", "Formato", "Estado", "Personas alcanzadas", "Guardados", "Compartidos",
                   "Comentarios", "Guardados por cada mil", "Nota de viralidad (de 100)", "Se guarda (35)", "Se manda (20)", "Público (15)", "Aguanta (15)", "Arranque (15)", "Qué le falta"], [], n)
    for r in range(5, 5 + n):
        h.cell(r, 1).number_format = "dd/mm/yyyy"
        h.cell(r, 3).fill = h.cell(r, 5).fill = PatternFill("solid", fgColor=AMARILLO)
        h.cell(r, 16, f'=IF(OR(L{r}="",M{r}=""),"",IFERROR(1000*M{r}/L{r},""))').number_format = "0.0"
        h.cell(r, 17, f'=IF(COUNT(R{r}:V{r})=0,"",SUM(R{r}:V{r}))')
    for letra, opciones in {"C": ["Sí", "No", "Cambiar"], "F": c["lineas"], "G": c["series"], "J": ["Vídeo", "Imagen", "Carrusel", "Historia"], "K": ["Borrador", "Agendada", "Publicada", "Cancelada"]}.items():
        lista(h, f"{letra}5:{letra}{4 + n}", [x.replace(",", " ") for x in opciones])
    semaforo(h, f"C5:C{4 + n}", {"Sí": VERDE, "No": ROJO, "Cambiar": OCRE})
    h.freeze_panes = "D5"

    # Qué funciona
    h = b.hoja("Qué funciona", "Qué funciona y qué repetir", "Se lee entera antes de crear cualquier pieza. Aquí queda cada comentario tuyo.", [44, 60, 22, 22, 20, 20, 16])
    b.seccion(h, 4, "Un anuncio pasa por tres puertas: que se queden, que toquen y que compren")
    s = b.tabla(h, 5, ["Tipo de pieza", "Qué nos dice", "Siguen al segundo 3", "Clics por cada 100 veces que sale", "Clientes por cada 100 clics", "Costo por cliente"], [], 8)
    b.seccion(h, s + 1, "La receta para lo próximo")
    s = b.tabla(h, s + 2, ["Momento", "Qué pasa"], [["Segundo 0", "Algo que se mueve, o una persona de verdad mirando a la cámara. Nunca un título quieto."], ["Antes del segundo 2", "Decir qué es."],
                                                 ["Del 3 al 6", "El producto, grande. Nada se para."], ["Antes del segundo 6", "Lo que quita la duda, y dónde."], ["Final", "Una pregunta y una sola invitación."]], 3)
    b.seccion(h, s + 1, "Lo que te gustó: para repetir")
    s = b.tabla(h, s + 2, ["Qué", "Por qué"], [], 12)
    b.seccion(h, s + 1, "Lo que corregiste: para no repetir")
    s = b.tabla(h, s + 2, ["Qué", "Cómo se hace"], [], 20)
    b.seccion(h, s + 1, "Lo que sabemos y lo que no", "Para no volver a probar lo mismo.")
    i0 = s + 4
    s = b.tabla(h, s + 3, ["Qué sabemos", "El dato", "Qué tan seguro", "Tema"], [], 40)
    lista(h, f"C{i0}:C{s - 1}", ["Comprobado", "Orienta", "Falta saber"])

    # Piezas
    h = b.hoja("Piezas", "Las piezas, una por una", "Primero los anuncios; más abajo, lo publicado sin pagar. Escribe en «Tu comentario» lo que cambiarías.", [16, 40, 16, 34, 40, 40, 18] + [13] * 10)
    b.seccion(h, 4, "Anuncios")
    i0 = 6
    s = b.tabla(h, 5, ["Línea", "Pieza", "Ver", "Tu comentario", "Dónde se cae", "Qué le mejoraría", "Tipo", "Gasto", "Clientes", "Costo por cliente", "Siguen al segundo 1", "Siguen al segundo 3", "Siguen al segundo 5", "Siguen al segundo 10",
                      "Clics por cada 100 veces que sale", "Clientes por cada 100 clics", "Cuánto confiar"], [], 60)
    for r in range(i0, s):
        h.cell(r, 10, f'=IF(OR(H{r}="",I{r}=""),"",IFERROR(H{r}/I{r},""))').number_format = "#,##0.00"
        h.cell(r, 17, f'=IF(I{r}="","",IF(I{r}>=50,"Mucho",IF(I{r}>=15,"Regular","Poco")))')
    b.seccion(h, s + 1, "Publicado sin pagar")
    b.tabla(h, s + 2, ["Línea", "Pieza", "Ver", "Tu comentario", "Qué pasó", "Qué repetir", "Red", "Personas", "Guardados", "Compartidos", "Comentarios"], [], 80)

    # Cómo se mide
    h = b.hoja("Cómo se mide", "Cómo se cuenta cada número", "Semana de lunes a domingo, " + c["zona_horaria"] + ". No cuentan las cuentas del equipo.", [44, 80, 18, 24])
    s = b.tabla(h, 4, ["Número", "Cómo se cuenta", "De dónde sale", "Quién puso la meta"], [[m["nombre"], m["como"], m["fuente"], m.get("quien")] for m in M] + [
        ["Hoy (últimos 7 días)", "La última fila llena de «Día a día».", "Se calcula"], ["Al paso de hoy", "El promedio de las dos últimas semanas. No es una predicción.", "Se calcula"],
        ["Cuánto confiar", "Mucho con 50 clientes o más; regular, de 15 a 49; poco, con menos.", "Se calcula"],
        ["Nota de viralidad", "Suma cinco cosas: si se guarda, si se manda, el público, si aguanta y el arranque. Orienta, no promete.", "scripts/viralidad.py"]])
    return b.wb


if __name__ == "__main__":
    args = sys.argv[1:]
    n = 52
    if "--semanas" in args:
        i = args.index("--semanas")
        n = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2:
        raise SystemExit(__doc__)
    ficha = lee_ficha(args[0])
    if ficha.get("hoja"):
        raise SystemExit(f"Esta marca ya tiene hoja: {ficha['hoja']}\nSe actualiza esa. Volver a crearla borraría lo que escribió el dueño.")
    crear(ficha, n).save(args[1])
    print(f"Lista: {args[1]}. Súbela a Google Sheets y guarda el enlace en la ficha, campo «hoja».")
