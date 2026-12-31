"""
Generador genérico de evaluaciones en PDF.

Cada evaluación produce DOS archivos:
  * <nombre>.pdf             → solo preguntas + hoja de respuestas (para el estudiante)
  * <nombre>_solucionario.pdf → mismas preguntas, respuesta correcta marcada y explicación
                                de por qué es correcta y por qué cada opción incorrecta no lo es.

Formato de cada pregunta (diccionario):
  {
    "tema": "Sección del examen",
    "pregunta": "Texto en español",               # obligatorio
    "pregunta_en": "Text in English",             # opcional (examen final bilingüe)
    "codigo": "código opcional",
    "opciones": [("texto ES", "explicación"), ...]  # 4 opciones; o con inglés:
                [("text EN", "texto ES", "explicación"), ...]
    "correcta": 0,                                 # índice de la opción correcta
    "resumen": "Idea clave (opcional)",
    "fijar_orden": False,                          # True = no reordenar opciones
  }
"""
import random

from reportlab.lib.units import cm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer

from marcado import en_linea
from pdf_estilos import E, P, caja, codigo, construir, esc, lista, portada, tabla

LETRAS = "ABCD"


def balancear(preguntas, semilla=1):
    """Reparte las respuestas correctas entre A, B, C y D de forma determinista."""
    rnd = random.Random(semilla)
    objetivos = [i % 4 for i in range(len(preguntas))]
    rnd.shuffle(objetivos)
    salida = []
    for preg, destino in zip(preguntas, objetivos):
        preg = dict(preg)
        if not preg.get("fijar_orden"):
            ops = list(preg["opciones"])
            buena = ops.pop(preg["correcta"])
            ops.insert(destino, buena)
            preg["opciones"], preg["correcta"] = ops, destino
        salida.append(preg)
    return salida


def _limpiar(texto):
    """Escapa caracteres especiales (&, <, >) y respeta saltos de línea."""
    return None if texto is None else en_linea(texto).replace("\n", "<br/>")


def _textos_opcion(op):
    """Devuelve (texto_en, texto_es, explicacion) para opciones de 2 o 3 campos, ya escapados."""
    if len(op) == 3:
        return tuple(_limpiar(t) for t in op)
    return (None, _limpiar(op[0]), _limpiar(op[1]))


def _bloque_pregunta(n, q, con_solucion):
    bilingue = bool(q.get("pregunta_en"))
    partes = []
    if bilingue:
        partes.append(Paragraph(f"Question {n}. {_limpiar(q['pregunta_en'])}", E["pregunta"]))
        partes.append(Paragraph(f"<i>Pregunta {n}. {_limpiar(q['pregunta'])}</i>", E["traduccion"]))
    else:
        partes.append(Paragraph(f"Pregunta {n}. {_limpiar(q['pregunta'])}", E["pregunta"]))
    if q.get("codigo"):
        partes.append(codigo(q["codigo"]))
    for i, op in enumerate(q["opciones"]):
        en, es, explicacion = _textos_opcion(op)
        letra = LETRAS[i]
        es_correcta = i == q["correcta"]
        marca = ""
        if con_solucion:
            marca = (" <font color='#00b894'><b>[CORRECTA]</b></font>" if es_correcta
                     else " <font color='#ec4647'><b>[INCORRECTA]</b></font>")
        if bilingue:
            partes.append(Paragraph(f"<b>{letra}.</b> {en}{marca}", E["opcion"]))
            if es != en:  # el código no se traduce
                partes.append(Paragraph(f"<i>{es}</i>", E["opcion_trad"]))
        else:
            partes.append(Paragraph(f"<b>{letra}.</b> {es}{marca}", E["opcion"]))
        if con_solucion:
            etiqueta = "Por qué es correcta:" if es_correcta else "Por qué no:"
            color = "#00b894" if es_correcta else "#ec4647"
            partes.append(Paragraph(f"<font color='{color}'><b>{etiqueta}</b></font> {explicacion}",
                                    E["explicacion"]))
    if con_solucion:
        resumen = q.get("resumen")
        texto = f"<b>Respuesta: {LETRAS[q['correcta']]}</b> · Tema: {esc(q['tema'])}"
        if resumen:
            texto += f"<br/><b>Idea clave:</b> {_limpiar(resumen)}"
        partes.append(Paragraph(texto, E["resumen"]))
    partes.append(Spacer(1, 6))
    return KeepTogether(partes)


def construir_evaluacion(preguntas, ruta_base, titulo, subtitulo, encabezado, minutos=None,
                         instrucciones_extra=None, nota_origen=None):
    """Genera <ruta_base>.pdf y <ruta_base>_solucionario.pdf."""
    total = len(preguntas)
    minutos = minutos or total * 2
    bilingue = any(q.get("pregunta_en") for q in preguntas)

    for con_solucion in (False, True):
        el = []
        tipo = "Solucionario explicado" if con_solucion else "Evaluación"
        el += portada(f"{titulo}<br/>{tipo}", subtitulo,
                      f"{total} preguntas de opción múltiple · Tiempo sugerido: {minutos} minutos · "
                      "Aprobación sugerida: 80 %")
        if not con_solucion:
            el.append(P("Instrucciones", "h1"))
            items = [
                "Responde sin consultar el material. Simula las condiciones del examen.",
                "Cada pregunta tiene <b>una sola respuesta correcta</b>.",
                f"Cronométrate: {minutos} minutos (el examen real da unos 2 minutos por pregunta).",
                "Anota tus respuestas en la hoja de respuestas y luego revisa el <b>solucionario</b>, "
                "que está en un PDF aparte.",
            ]
            if bilingue:
                items.insert(1, "Cada pregunta está en <b>inglés</b>, como en el examen real, con su "
                                "<b>traducción al español</b> en cursiva. Intenta responder leyendo primero "
                                "el inglés.")
            if instrucciones_extra:
                items += instrucciones_extra
            el += lista(items, numerada=True)
            if nota_origen:
                el.append(caja("nota", nota_origen))
            el.append(caja("tip", "Elimina primero las opciones claramente falsas (afirmaciones absolutas, "
                                  "funciones que no existen) y luego decide entre las restantes."))
            el.append(Spacer(1, 0.3 * cm))
            el.append(P("Hoja de respuestas", "h2"))
            filas = []
            for i in range(0, total, 5):
                fila = [f"{j + 1}. ____" for j in range(i, min(i + 5, total))]
                filas.append(fila + [""] * (5 - len(fila)))
            el += tabla(["Respuestas"] + [""] * 4, filas)
            el.append(PageBreak())
            el.append(P("Preguntas", "h1"))
        else:
            el.append(P("Cómo usar este solucionario", "h1"))
            el += lista([
                "Responde primero la evaluación <b>sin mirar este documento</b>.",
                "Para cada pregunta encontrarás la opción correcta marcada como [CORRECTA] y, debajo de "
                "<b>cada</b> opción, la explicación de por qué es correcta o por qué no lo es.",
                "Lee también las explicaciones de las preguntas que acertaste: los distractores son "
                "las trampas que verás en el examen.",
            ], numerada=True)
            el.append(P("Clave rápida", "h2"))
            filas = []
            for i in range(0, total, 5):
                fila = [f"{j + 1}. <b>{LETRAS[preguntas[j]['correcta']]}</b>"
                        for j in range(i, min(i + 5, total))]
                filas.append(fila + [""] * (5 - len(fila)))
            el += tabla(["Clave"] + [""] * 4, filas)
            el.append(P("¿Cómo te fue?", "h2"))
            el += tabla(["Aciertos", "Interpretación", "Siguiente paso"], [
                [f"{round(total * 0.9)} a {total}", "Excelente dominio.", "Continúa."],
                [f"{round(total * 0.8)} a {round(total * 0.9) - 1}", "Buen nivel (aprobado).",
                 "Repasa las explicaciones de tus errores y continúa."],
                [f"{round(total * 0.6)} a {round(total * 0.8) - 1}", "Base parcial.",
                 "Vuelve a estudiar los temas de tus errores."],
                [f"0 a {round(total * 0.6) - 1}", "Hace falta repasar.",
                 "Repite el material completo antes de seguir."],
            ], anchos=[1, 2, 3])
            el.append(PageBreak())
            el.append(P("Preguntas resueltas", "h1"))
        for n, q in enumerate(preguntas, 1):
            el.append(_bloque_pregunta(n, q, con_solucion))
        ruta = f"{ruta_base}_solucionario.pdf" if con_solucion else f"{ruta_base}.pdf"
        construir(ruta, el, f"{titulo} - {tipo}", f"{encabezado} · {tipo}")
