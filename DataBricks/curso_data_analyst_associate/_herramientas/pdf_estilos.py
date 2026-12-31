"""
Utilidades comunes para generar los PDF del curso con ReportLab.

Cada bloque describe su contenido como una lista de elementos (títulos, párrafos,
cajas de tips, tablas, código, figuras) y este módulo se encarga del estilo.
"""
import re
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)

# Paleta (validada para visualización de datos; ver skill dataviz)
AZUL = colors.HexColor("#257de0")
NARANJA = colors.HexColor("#f47230")
AQUA = colors.HexColor("#00b894")
AMARILLO = colors.HexColor("#f2a600")
ROJO = colors.HexColor("#ec4647")
TEXTO = colors.HexColor("#191919")
TEXTO_2 = colors.HexColor("#666666")
FONDO_SUAVE = colors.HexColor("#f3f6fa")
BORDE = colors.HexColor("#d5dbe3")

# Fuentes: Liberation Sans (texto) y DejaVu Sans Mono (código); si no existen, Helvetica/Courier
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_LIB = Path("/usr/share/fonts/truetype/liberation")
_DEJAVU = Path("/usr/share/fonts/truetype/dejavu")
if (_LIB / "LiberationSans-Regular.ttf").exists():
    for nombre, archivo in [("Base", "Regular"), ("Base-Bold", "Bold"),
                            ("Base-Oblique", "Italic"), ("Base-BoldOblique", "BoldItalic")]:
        pdfmetrics.registerFont(TTFont(nombre, str(_LIB / f"LiberationSans-{archivo}.ttf")))
    addMapping("Base", 0, 0, "Base"); addMapping("Base", 1, 0, "Base-Bold")
    addMapping("Base", 0, 1, "Base-Oblique"); addMapping("Base", 1, 1, "Base-BoldOblique")
    FUENTE, FUENTE_B = "Base", "Base-Bold"
else:
    FUENTE, FUENTE_B = "Helvetica", "Helvetica-Bold"
if (_DEJAVU / "DejaVuSansMono.ttf").exists():
    pdfmetrics.registerFont(TTFont("Mono", str(_DEJAVU / "DejaVuSansMono.ttf")))
    MONO = "Mono"
else:
    MONO = "Courier"

CERTIFICACION = "Databricks Certified Data Analyst Associate"

ANCHO, ALTO = A4
MARGEN = 2 * cm
ANCHO_UTIL = ANCHO - 2 * MARGEN

_base = getSampleStyleSheet()
E = {
    "titulo": ParagraphStyle("titulo", parent=_base["Title"], fontName=FUENTE_B,
                             fontSize=26, leading=32, textColor=TEXTO, alignment=TA_CENTER),
    "subtitulo": ParagraphStyle("subtitulo", parent=_base["Normal"], fontName=FUENTE, fontSize=13, leading=18,
                                textColor=TEXTO_2, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", parent=_base["Heading1"], fontName=FUENTE_B, fontSize=18,
                         leading=22, textColor=AZUL, spaceBefore=6, spaceAfter=8, keepWithNext=1),
    "h2": ParagraphStyle("h2", parent=_base["Heading2"], fontName=FUENTE_B, fontSize=13.5,
                         leading=17, textColor=TEXTO, spaceBefore=10, spaceAfter=4, keepWithNext=1),
    "p": ParagraphStyle("p", parent=_base["BodyText"], fontName=FUENTE, fontSize=10.5,
                        leading=15, textColor=TEXTO, spaceAfter=6),
    "li": ParagraphStyle("li", parent=_base["BodyText"], fontName=FUENTE, fontSize=10.5,
                         leading=14.5, textColor=TEXTO, leftIndent=14, bulletIndent=4,
                         spaceAfter=2),
    "celda": ParagraphStyle("celda", parent=_base["BodyText"], fontName=FUENTE, fontSize=9,
                            leading=11.5, textColor=TEXTO),
    "celda_h": ParagraphStyle("celda_h", parent=_base["BodyText"], fontName=FUENTE_B,
                              fontSize=9, leading=11.5, textColor=colors.white),
    "code": ParagraphStyle("code", fontName=MONO, fontSize=8.6, leading=11, textColor=TEXTO),
    "pie": ParagraphStyle("pie", parent=_base["Normal"], fontName=FUENTE, fontSize=8.5, leading=11,
                          textColor=TEXTO_2, alignment=TA_CENTER),
    "traduccion": ParagraphStyle("traduccion", parent=_base["BodyText"], fontName=FUENTE,
                                 fontSize=9.5, leading=12.5, textColor=TEXTO_2, spaceAfter=3),
    "opcion_trad": ParagraphStyle("opcion_trad", parent=_base["BodyText"], fontName=FUENTE,
                                  fontSize=9, leading=11.5, textColor=TEXTO_2, leftIndent=30,
                                  spaceAfter=2),
    "explicacion": ParagraphStyle("explicacion", parent=_base["BodyText"], fontName=FUENTE,
                                  fontSize=9, leading=12, textColor=TEXTO, leftIndent=30,
                                  spaceAfter=4),
    "resumen": ParagraphStyle("resumen", parent=_base["BodyText"], fontName=FUENTE, fontSize=9.5,
                              leading=13, textColor=TEXTO, leftIndent=16, backColor=FONDO_SUAVE,
                              borderPadding=(5, 6, 5, 6), spaceBefore=6, spaceAfter=6),
    "nota_pie": ParagraphStyle("nota_pie", parent=_base["Normal"], fontName=FUENTE, fontSize=7.2,
                               leading=8.8, textColor=TEXTO_2),
    "caja": ParagraphStyle("caja", parent=_base["BodyText"], fontName=FUENTE, fontSize=10,
                           leading=14, textColor=TEXTO),
    "pregunta": ParagraphStyle("pregunta", parent=_base["BodyText"], fontName=FUENTE_B,
                               fontSize=10.5, leading=14.5, textColor=TEXTO, spaceBefore=8,
                               spaceAfter=3),
    "opcion": ParagraphStyle("opcion", parent=_base["BodyText"], fontName=FUENTE,
                             fontSize=10, leading=13.5, textColor=TEXTO, leftIndent=16,
                             spaceAfter=1),
}

CAJAS = {  # tipo: (etiqueta, color del borde)
    "examen": ("📝 EXAMEN", NARANJA),
    "tip": ("💡 TIP", AQUA),
    "alerta": ("⚠️ CUIDADO", ROJO),
    "nota": ("ℹ️ NOTA", AZUL),
    "bien": ("✅ BUENA PRÁCTICA", AQUA),
    "mal": ("❌ MALA PRÁCTICA", ROJO),
}
# Helvetica no tiene emojis: usamos solo el texto de la etiqueta
_SIN_EMOJI = {"examen": "EXAMEN", "tip": "TIP", "alerta": "CUIDADO", "nota": "NOTA",
              "bien": "BUENA PRÁCTICA", "mal": "MALA PRÁCTICA"}


# ─────────────────────────────── Notas al pie ───────────────────────────────
# Dentro de cualquier texto se puede escribir {{nota: texto de la nota}}. Se reemplaza por un
# número en superíndice y la nota se imprime al pie de la página donde aparece el párrafo.
_PATRON_NOTA = re.compile(r"\{\{nota:(.+?)\}\}", re.S)
_NOTAS = {}
_NOTAS_POR_PAGINA = defaultdict(list)
_NOTAS_IMPRESAS = set()
_CONTADOR = [0]
ALTO_ZONA_NOTAS = 1.9 * cm   # espacio reservado al pie de cada página


def _procesar_notas(texto):
    numeros = []

    def reemplazo(m):
        _CONTADOR[0] += 1
        n = _CONTADOR[0]
        _NOTAS[n] = m.group(1).strip()
        numeros.append(n)
        return f'<super><font color="#257de0" size="7">{n}</font></super>'

    return _PATRON_NOTA.sub(reemplazo, texto), numeros


class ParrafoConNotas(Paragraph):
    """Párrafo que registra sus notas al pie en la página donde se dibuja."""

    def __init__(self, texto, estilo, **kw):
        texto, self._notas = _procesar_notas(texto)
        super().__init__(texto, estilo, **kw)

    def split(self, ancho, alto):
        partes = super().split(ancho, alto)
        for parte in partes:
            parte.__class__ = ParrafoConNotas
            parte._notas = self._notas
        return partes

    def draw(self):
        pagina = self.canv.getPageNumber()
        for n in self._notas:
            if n not in _NOTAS_IMPRESAS:
                _NOTAS_IMPRESAS.add(n)
                _NOTAS_POR_PAGINA[pagina].append(n)
        super().draw()


def _dibujar_notas(canvas, doc):
    numeros = _NOTAS_POR_PAGINA.get(canvas.getPageNumber(), [])
    if not numeros:
        return
    y = 1.75 * cm
    parrafos = [Paragraph(f'<font color="#257de0"><b>{n}</b></font> {_NOTAS[n]}', E["nota_pie"])
                for n in numeros]
    alturas = [p.wrap(ANCHO_UTIL, ALTO)[1] for p in parrafos]
    for p, h in zip(reversed(parrafos), reversed(alturas)):
        p.drawOn(canvas, MARGEN, y)
        y += h + 1.5
    canvas.saveState()
    canvas.setStrokeColor(BORDE)
    canvas.line(MARGEN, y + 2, MARGEN + 5 * cm, y + 2)
    canvas.restoreState()


def P(texto, estilo="p"):
    return ParrafoConNotas(texto, E[estilo])


def lista(items, numerada=False):
    out = []
    for i, it in enumerate(items, 1):
        bullet = f"{i}." if numerada else "•"
        out.append(ParrafoConNotas(it, E["li"], bulletText=bullet))
    out.append(Spacer(1, 4))
    return out


def caja(tipo, texto):
    _, color = CAJAS[tipo]
    etiqueta = _SIN_EMOJI[tipo]
    hex_color = "#" + color.hexval()[2:]
    contenido = ParrafoConNotas(f'<font color="{hex_color}"><b>{etiqueta}</b></font><br/>{texto}',
                                E["caja"])
    t = Table([[contenido]], colWidths=[ANCHO_UTIL])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), FONDO_SUAVE),
        ("LINEBEFORE", (0, 0), (0, -1), 4, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def tabla(encabezados, filas, anchos=None):
    datos = [[Paragraph(h, E["celda_h"]) for h in encabezados]]
    datos += [[ParrafoConNotas(str(c), E["celda"]) for c in fila] for fila in filas]
    if anchos:
        total = sum(anchos)
        anchos = [ANCHO_UTIL * a / total for a in anchos]
    t = Table(datos, colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, FONDO_SUAVE]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return [t, Spacer(1, 10)]


MAX_COL_CODIGO = 88   # caracteres que caben en una línea de código


def _partir_linea(linea):
    """Parte una línea larga en un espacio y sangra la continuación, para que quepa en la página."""
    partes, sangria = [], " " * (len(linea) - len(linea.lstrip()) + 4)
    while len(linea) > MAX_COL_CODIGO:
        corte = linea.rfind(" ", len(sangria) + 1, MAX_COL_CODIGO)
        if corte < 0:
            break
        comentario = "-- " if linea.lstrip().startswith("--") else ""
        partes.append(linea[:corte])
        linea = sangria + comentario + linea[corte + 1:]
    return partes + [linea]


def codigo(texto):
    texto = "\n".join(p for l in texto.strip("\n").splitlines() for p in _partir_linea(l))
    pre = Preformatted(texto.strip("\n"), E["code"])
    t = Table([[pre]], colWidths=[ANCHO_UTIL])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f6f8fa")),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def figura(ruta_png, pie, ancho_cm=16):
    img = Image(str(ruta_png))
    proporcion = img.imageHeight / img.imageWidth
    img.drawWidth = ancho_cm * cm
    img.drawHeight = ancho_cm * cm * proporcion
    return KeepTogether([img, Spacer(1, 3), Paragraph(pie, E["pie"]), Spacer(1, 10)])


def portada(titulo, subtitulo, detalle):
    return [
        Spacer(1, 5 * cm),
        Paragraph("Preparación para la certificación", E["subtitulo"]),
        Paragraph(f"<b>{CERTIFICACION}</b>", E["subtitulo"]),
        Spacer(1, 1.2 * cm),
        Paragraph(titulo, E["titulo"]),
        Spacer(1, 0.6 * cm),
        Paragraph(subtitulo, E["subtitulo"]),
        Spacer(1, 3 * cm),
        Paragraph(detalle, E["pie"]),
        PageBreak(),
    ]


def esc(texto):
    """Escapa texto para usarlo dentro de un Paragraph (por ejemplo, código en línea)."""
    return escape(texto)


def construir(ruta_pdf, elementos, titulo_doc, encabezado):
    ruta_pdf = Path(ruta_pdf)
    ruta_pdf.parent.mkdir(parents=True, exist_ok=True)

    def decorar(canvas, doc):
        if doc.page == 1:
            return
        canvas.saveState()
        canvas.setStrokeColor(BORDE)
        canvas.line(MARGEN, ALTO - 1.4 * cm, ANCHO - MARGEN, ALTO - 1.4 * cm)
        canvas.setFont(FUENTE, 8.5)
        canvas.setFillColor(TEXTO_2)
        canvas.drawString(MARGEN, ALTO - 1.2 * cm, encabezado)
        canvas.drawRightString(ANCHO - MARGEN, 1.0 * cm, f"Página {doc.page}")
        canvas.drawString(MARGEN, 1.0 * cm, "Comunidad de Ingeniería de Datos")
        canvas.restoreState()

    hay_notas = bool(_NOTAS)
    margen_inferior = 1.6 * cm + (ALTO_ZONA_NOTAS if hay_notas else 0.4 * cm)
    doc = BaseDocTemplate(str(ruta_pdf), pagesize=A4, leftMargin=MARGEN, rightMargin=MARGEN,
                          topMargin=2 * cm, bottomMargin=margen_inferior, title=titulo_doc,
                          author="Comunidad de Ingeniería de Datos")
    marco = Frame(MARGEN, margen_inferior, ANCHO_UTIL, ALTO - 2 * cm - margen_inferior, id="cuerpo")
    doc.addPageTemplates([PageTemplate(id="pagina", frames=[marco], onPage=decorar,
                                       onPageEnd=_dibujar_notas)])
    doc.build(elementos)
    # Se limpian las notas para el siguiente documento
    huerfanas = set(_NOTAS) - _NOTAS_IMPRESAS
    if huerfanas:
        print(f"⚠️ Notas sin imprimir: {sorted(huerfanas)}")
    _NOTAS.clear(); _NOTAS_POR_PAGINA.clear(); _NOTAS_IMPRESAS.clear(); _CONTADOR[0] = 0


def nota_link(titulo, url):
    """Atajo para escribir una nota con enlace: {{nota: Título. <link>url</link>}}."""
    return f"{{{{nota:{titulo}. <link href='{url}' color='#257de0'>{url}</link>}}}}"
