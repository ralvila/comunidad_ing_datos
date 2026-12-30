"""Convierte el Markdown sencillo del contenido en texto con formato para los PDF (ReportLab)."""
import re
from xml.sax.saxutils import escape

EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u23E9-\u23FA\u2B00-\u2BFF]+ ?")
REF = re.compile(r"\{\{([^|{}]+)\|([^{}]+)\}\}")


def en_linea(texto, notas=False):
    """**negrita**, *cursiva*, `código`, [enlace](url) y, si notas=True, {{Título|url}} como nota al pie."""
    trozos, guardados = re.split(r"(`[^`]+`)", texto), []
    for t in trozos:
        if len(t) > 2 and t[0] == t[-1] == "`":
            guardados.append(f'<font name="Mono" size="85%">{escape(t[1:-1])}</font>')
            continue
        refs = []

        def guardar_ref(m):
            refs.append((m.group(1), m.group(2)))
            return f"\x00{len(refs) - 1}\x00"
        t = REF.sub(guardar_ref if notas else "", t)
        t = escape(EMOJI.sub("", t))
        t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2" color="#257de0">\1</link>', t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)\*(?![\w*])", r"<i>\1</i>", t)
        t = re.sub("\x00(\\d+)\x00", lambda m: "{{nota:%s. <link href='%s' color='#257de0'>%s</link>}}" % (
            escape(refs[int(m.group(1))][0]), refs[int(m.group(1))][1], refs[int(m.group(1))][1]), t)
        guardados.append(t)
    salida = "".join(guardados)
    # negrita o cursiva que abarca un trozo de código
    salida = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", salida)
    return salida.replace('size="85%"', 'size="8.6"')


def bloques_pdf(md, notas=True):
    """Markdown -> elementos de ReportLab: títulos ###, listas, tablas, código, citas y párrafos."""
    from pdf_estilos import P, caja, codigo, lista, tabla
    lineas, i, el = md.strip("\n").split("\n"), 0, []
    f = lambda t: en_linea(t, notas)  # noqa: E731
    while i < len(lineas):
        l = lineas[i]
        if not l.strip():
            i += 1
        elif l.startswith("```"):
            j = i + 1
            while not lineas[j].startswith("```"):
                j += 1
            el.append(codigo("\n".join(lineas[i + 1:j])))
            i = j + 1
        elif l.startswith("#"):
            el.append(P(f(l.lstrip("# ")), "h2"))
            i += 1
        elif l.startswith("|"):
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                filas.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lineas[i].strip())[1:-1]])
                i += 1
            datos = [fila for k, fila in enumerate(filas) if k != 1]
            largos = [max(max(len(REF.sub("", fila[c])) for fila in datos), 6) for c in range(len(datos[0]))]
            anchos = [min(max(x, 9), 60) ** 0.75 for x in largos]
            el += tabla([f(c) for c in datos[0]], [[f(c) for c in fila] for fila in datos[1:]], anchos=anchos)
        elif re.match(r"\s*([*-]|\d+\.) ", l):
            items, num = [], bool(re.match(r"\s*\d+\.", l))
            while i < len(lineas) and lineas[i].strip():
                if re.match(r"\s*([*-]|\d+\.) ", lineas[i]):
                    items.append(re.sub(r"^\s*([*-]|\d+\.) ", "", lineas[i]))
                else:
                    items[-1] += " " + lineas[i].strip()
                i += 1
            el += lista([f(x) for x in items], numerada=num)
        elif l.startswith(">"):
            t = []
            while i < len(lineas) and lineas[i].strip():
                t.append(re.sub(r"^> ?", "", lineas[i]).strip())
                i += 1
            el.append(caja("nota", f(" ".join(t))))
        else:
            t = []
            while i < len(lineas) and lineas[i].strip() and not re.match(r"(```|#|\||>|\s*([*-]|\d+\.) )", lineas[i]):
                t.append(lineas[i].strip())
                i += 1
            if not t:                      # línea que parece lista pero no lo es: evita un bucle infinito
                t, i = [lineas[i]], i + 1
            el.append(P(f(" ".join(t))))
    return el
