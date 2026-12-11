"""
Utilidades comunes para generar los PDF del curso con ReportLab.

Cada bloque describe su contenido como una lista de elementos (títulos, párrafos,
cajas de tips, tablas, código, figuras) y este módulo se encarga del estilo.
"""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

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
                         leading=22, textColor=AZUL, spaceBefore=6, spaceAfter=8),
    "h2": ParagraphStyle("h2", parent=_base["Heading2"], fontName=FUENTE_B, fontSize=13.5,
                         leading=17, textColor=TEXTO, spaceBefore=10, spaceAfter=4),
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


def P(texto, estilo="p"):
    return Paragraph(texto, E[estilo])


def lista(items, numerada=False):
    out = []
    for i, it in enumerate(items, 1):
        bullet = f"{i}." if numerada else "•"
        out.append(Paragraph(it, E["li"], bulletText=bullet))
    out.append(Spacer(1, 4))
    return out


def caja(tipo, texto):
    _, color = CAJAS[tipo]
    etiqueta = _SIN_EMOJI[tipo]
    hex_color = "#" + color.hexval()[2:]
    contenido = Paragraph(f'<font color="{hex_color}"><b>{etiqueta}</b></font><br/>{texto}',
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
    datos += [[Paragraph(str(c), E["celda"]) for c in fila] for fila in filas]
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


def codigo(texto):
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
        Paragraph("<b>Databricks Certified Associate Developer for Apache Spark</b>", E["subtitulo"]),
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
        canvas.drawRightString(ANCHO - MARGEN, 1.2 * cm, f"Página {doc.page}")
        canvas.drawString(MARGEN, 1.2 * cm, "Comunidad de Ingeniería de Datos")
        canvas.restoreState()

    doc = SimpleDocTemplate(str(ruta_pdf), pagesize=A4, leftMargin=MARGEN, rightMargin=MARGEN,
                            topMargin=2 * cm, bottomMargin=2 * cm, title=titulo_doc,
                            author="Comunidad de Ingeniería de Datos")
    doc.build(elementos, onFirstPage=decorar, onLaterPages=decorar)
    print(f"PDF escrito: {ruta_pdf}")
