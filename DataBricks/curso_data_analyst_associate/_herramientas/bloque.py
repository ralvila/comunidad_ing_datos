"""Un bloque del curso: se describe una sola vez (contenido/bNN.py) y de ahí salen los notebooks, los PDF y el README."""
import json
import re
import tempfile
from pathlib import Path

from configuracion import COMPROBAR, CONFIG, DATOS, MD_CONFIG
from marcado import REF, bloques_pdf, en_linea
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
CACHE = Path(__file__).resolve().parent / "_cache"
DBX = "https://docs.databricks.com/aws/en/"
GUIA = ("https://www.databricks.com/sites/default/files/2026-10/"
        "Databricks-Certified-Data-Analyst-Associate-Exam-Guide-August-2026.pdf")
SECCIONES = {1: ("Understanding of Databricks Data Intelligence Platform", 11), 2: ("Managing Data", 8),
             3: ("Importing Data", 5), 4: ("Executing Queries Using Databricks SQL and SQL Warehouses", 20),
             5: ("Analyzing Queries", 15), 6: ("Working with Dashboards and Visualizations", 16),
             7: ("Developing, Sharing, and Maintaining AI/BI Genie Agents (Genie Spaces)", 12),
             8: ("Data Modeling with Databricks SQL", 5), 9: ("Securing Data", 8)}
SIMBOLO = {"si": "✅ Sí", "no": "❌ No", "depende": "⚠️ Depende"}
NIVEL = {"🟢": "fácil", "🟡": "medio", "🔴": "difícil", "🟣": "súper difícil"}
NOTA = ("Preguntas originales, escritas siguiendo los objetivos de la guía oficial del examen (actualizada el 8 de octubre "
        "de 2026). En el examen real las preguntas están en inglés; por eso conservamos los términos técnicos en inglés.")


class Bloque:
    def __init__(self, n, sufijo, titulo, corto, objetivo, objetivos, temas, examen):
        self.n, self.sufijo, self.titulo, self.corto, self.objetivo = n, sufijo, titulo, corto, objetivo
        self.objetivos, self.temas, self.examen = objetivos, temas, examen
        self.items, self.resueltos, self.ejercicios, self.preguntas = [], [], [], []
        self.glos, self.puntos, self.borrar, self.preparacion, self.titulos = [], [], [], None, []
        self.bien, self.mal, self.tips = [], [], []

    # ───────────── contenido ─────────────
    def prep(self, texto, sql=None, py=None):
        self.preparacion = (texto, sql, py)

    def sec(self, titulo, md):
        self.titulos.append(titulo)
        self.items.append(("sec", titulo, md))

    def md(self, md):
        self.items.append(("md", md))

    def sql(self, codigo, dbx=False):
        c = codigo.strip("\n")
        self.items.append(("sql", ("-- 🧱 Solo en Databricks\n" + c) if dbx else c))

    def py(self, codigo):
        self.items.append(("py", codigo.strip("\n")))

    def fig(self, funcion, pie, *a, **k):
        self.items.append(("fig", funcion, pie, a, k))

    def casos(self, titulo, *casos):
        assert all(c[1] in SIMBOLO and len(c) == 3 for c in casos), casos
        self.items.append(("casos", titulo, casos))

    def consejos(self, bien, mal, examen):
        self.bien, self.mal, self.tips = bien, mal, examen

    def resuelto(self, nivel, titulo, enunciado, explicacion, sql):
        self.resueltos.append((nivel, titulo, enunciado, explicacion, sql.strip("\n")))

    def ejercicio(self, cod, titulo, enunciado, pistas, solucion):
        nivel = {"m": "🟡", "d": "🔴", "s": "🟣"}[cod[0]]
        self.ejercicios.append((cod, nivel, titulo, enunciado, pistas, solucion.strip("\n")))

    def q(self, tema, pregunta, *opciones, codigo=None, resumen=None):
        assert len(opciones) == 4 and all(len(o) == 2 for o in opciones) and len({o[0] for o in opciones}) == 4, pregunta
        d = {"tema": tema, "pregunta": pregunta, "opciones": list(opciones), "correcta": 0, "resumen": resumen}
        if codigo:
            d["codigo"] = codigo.strip("\n")
        self.preguntas.append(d)

    def glosario(self, *filas):
        self.glos = filas

    def resumen(self, *puntos):
        self.puntos = puntos

    def limpiar(self, *sentencias):
        self.borrar = sentencias

    # ───────────── rutas ─────────────
    @property
    def carpeta(self):
        return RAIZ / f"bloque_{self.n:02d}_{self.sufijo}"

    def ruta(self, pieza):
        return self.carpeta / f"B{self.n:02d}_{pieza}"

    @property
    def ruta_teoria(self):
        return self.ruta(f"teoria_{self.sufijo}.ipynb")

    def secciones(self, md=True):
        return "\n".join(f"* Sección {s}, *{SECCIONES[s][0]}* ({SECCIONES[s][1]} % del examen): {t}"
                         for s, t in self.examen.items())

    # ───────────── notebooks ─────────────
    def _inicio(self, nb):
        nb.md(MD_CONFIG)
        nb.code(CONFIG)
        nb.code(DATOS)
        if self.preparacion:
            texto, sql, py = self.preparacion
            nb.md("### Preparación del bloque\n\n" + texto.strip())
            if py:
                nb.code(py)
            if sql:
                nb.code("%sql\n" + sql.strip("\n"))

    def _fin(self, nb):
        if self.borrar:
            nb.md("**Limpieza** (borra solo lo que creó este notebook; las tablas de Tienda Andina se quedan):")
            nb.code("%sql\n" + ";\n".join(self.borrar) + ";")

    def teoria(self):
        nb = Notebook()
        secs = ["Configuración y datos"] + self.titulos + ["Buenas prácticas, errores comunes y consejos para el examen",
                                                          "Ejercicios con solución explicada", "Resumen"]
        nb.md(f"# Bloque {self.n} · {self.titulo}\n\n**Curso:** Databricks Certified Data Analyst Associate · "
              "**Tiempo estimado:** 2 a 3 horas\n\n## 🎯 Al terminar podrás\n\n" + "\n".join(f"* {o}" for o in self.objetivos) +
              f"\n\n## 🧭 Relación con el examen\n\n{self.secciones()}\n\nFuente: [guía oficial del examen]({GUIA}).\n\n"
              "## 📚 Contenido\n\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(secs)) +
              "\n\n> 📖 Los números en superíndice llevan a la lista **Para profundizar** del final de cada tema.")
        self._inicio(nb)
        num, ref, cola = 0, [0], []

        def convertir(md):
            def r(m):
                ref[0] += 1
                cola.append((ref[0], m.group(1), m.group(2)))
                return f"<sup>[[{ref[0]}]](#ref{ref[0]})</sup>"
            return REF.sub(r, md.strip("\n"))

        def vaciar():
            if cola:
                nb.md("#### 📖 Para profundizar\n\n" + "\n".join(
                    f'<a id="ref{a}"></a>**[{a}]** {t}: <{u}>  ' for a, t, u in cola))
                cola.clear()
        for it in self.items:
            if it[0] == "sec":
                vaciar()
                num += 1
                nb.md(f"---\n## {num}. {it[1]}\n\n{convertir(it[2])}")
            elif it[0] == "md":
                nb.md(convertir(it[1]))
            elif it[0] == "sql":
                nb.code("%sql\n" + it[1])
            elif it[0] == "py":
                nb.code(it[1])
            elif it[0] == "casos":
                nb.md(f"#### 🧪 Casos hipotéticos: {it[1]}\n\nDecide tú antes de abrir la respuesta.\n\n" + "\n\n".join(
                    f"**Caso {i}.** {s}\n\n<details><summary>Respuesta</summary>\n\n**{SIMBOLO[v]}.** {p}\n\n</details>"
                    for i, (s, v, p) in enumerate(it[2], 1)))
        vaciar()
        lista = lambda xs: "\n".join(f"* {x}" for x in xs)  # noqa: E731
        nb.md(f"---\n## {num + 1}. Buenas prácticas, errores comunes y consejos para el examen\n\n**✅ Buenas prácticas**\n\n"
              f"{lista(self.bien)}\n\n**❌ Errores comunes**\n\n{lista(self.mal)}\n\n**🎯 Para el examen**\n\n{lista(self.tips)}")
        nb.md(f"---\n## {num + 2}. Ejercicios con solución explicada\n\nIntenta cada uno antes de abrir la solución.")
        for i, (niv, t, enun, exp, sql) in enumerate(self.resueltos, 1):
            nb.md(f"### {niv} Ejercicio {i} ({NIVEL[niv]}) · {t}\n\n{enun.strip()}")
            nb.code("%sql\nSELECT 'escribe aquí tu consulta' AS pendiente")
            nb.md(f"<details><summary><b>👀 Ver la explicación</b></summary>\n\n{exp.strip()}\n\n</details>\n\n"
                  "La solución está en la celda siguiente:")
            nb.code("%sql\n" + sql)
        nb.md(f"---\n## {num + 3}. Resumen\n\n{lista(self.puntos)}\n\n**Siguiente:** `B{self.n:02d}_guia_teorica.pdf` → "
              f"`B{self.n:02d}_ejercicios.ipynb` → `B{self.n:02d}_evaluacion.pdf`.")
        self._fin(nb)
        nb.guardar(self.ruta_teoria)

    def _cache(self):
        f = CACHE / f"b{self.n:02d}.json"
        return json.loads(f.read_text()) if f.exists() else {}

    def cuaderno(self, resuelto=False, destino=None):
        """Cuaderno de ejercicios. Con resuelto=True pone la solución de referencia (solo para las pruebas)."""
        esperados = self._cache().get("ejercicios", {})
        nb = Notebook()
        nb.md(f"# Bloque {self.n} · Cuaderno de ejercicios: {self.titulo}\n\nSiete ejercicios de nivel 🟡 medio, 🔴 difícil y "
              "🟣 súper difícil, **con pistas y sin soluciones**.\n\n1. Ejecuta las celdas de configuración y de datos.\n"
              "2. En cada ejercicio, escribe tu consulta dentro de la vista temporal que se pide (por ejemplo `r_m1`).\n"
              "3. Ejecuta la celda **Comprobación**. No importan el orden de las filas ni el nombre de las columnas, pero sí "
              "**el orden de las columnas**. Los números se comparan con 2 decimales.\n"
              f"4. Si te atascas, abre las pistas una por una y repasa `{self.ruta_teoria.name}`.")
        self._inicio(nb)
        nb.code(COMPROBAR)
        anterior = None
        for cod, niv, t, enun, pistas, sol in self.ejercicios:
            if niv != anterior:
                nb.md(f"---\n# {niv} Nivel {NIVEL[niv]}")
                anterior = niv
            nb.md(f"## {niv} Ejercicio {cod.upper()} · {t}\n\n{enun.strip()}\n\nGuarda el resultado en la vista **`r_{cod}`**.")
            nb.md("\n".join(f"<details><summary>💡 Pista {i}</summary>\n\n{p}\n\n</details>\n" for i, p in enumerate(pistas, 1)))
            nb.code("%sql\n" + (sol if resuelto else f"-- ✍️ Tu solución\nCREATE OR REPLACE TEMP VIEW r_{cod} AS\n"
                                "SELECT 'escribe aquí tu consulta' AS pendiente;"))
            f, c, h = esperados.get(cod, (0, 0, ""))
            nb.code(f'# ✅ Comprobación\ncomprobar("{cod.upper()}", "r_{cod}", {f}, {c}, "{h}")')
        nb.md("---\n## 🏁 ¿Terminaste?\n\nSi todo dio ✅, haz la **evaluación** del bloque "
              f"(`B{self.n:02d}_evaluacion.pdf`) y corrígela con el solucionario.")
        if self.borrar:
            nb.code("%sql\n" + ";\n".join(self.borrar) + ";")
        nb.guardar(destino or self.ruta("ejercicios.ipynb"))

    # ───────────── PDF ─────────────
    def guia(self):
        from reportlab.lib.units import cm
        from reportlab.platypus import CondPageBreak
        from pdf_estilos import P, caja, codigo, construir, figura, lista, portada, tabla
        salidas = self._cache().get("salidas", [])
        tmp = Path(tempfile.mkdtemp())
        el = portada(f"Bloque {self.n}<br/>{en_linea(self.titulo)}", en_linea(self.corto),
                     "Guía teórica · Diciembre de 2026 · Basada en la guía oficial del examen (8 de octubre de 2026)")
        el += [P("Al terminar podrás", "h1")] + lista([en_linea(o) for o in self.objetivos])
        el += [P("Relación con el examen", "h2")] + bloques_pdf(self.secciones())
        el.append(P(en_linea(f"Esta guía contiene la misma teoría que el notebook `{self.ruta_teoria.name}`, para leer y repasar. "
                             "Los resultados que ves son los que obtienes al ejecutarlo con los datos de Tienda Andina.")))
        num = nsql = nfig = 0
        refs, casos = [], []
        for it in self.items:
            if it[0] == "sec":
                num += 1
                el += [CondPageBreak(6 * cm), P(f"{num}. {en_linea(it[1])}", "h1")] + bloques_pdf(it[2])
                refs += REF.findall(it[2])
            elif it[0] == "md":
                el += bloques_pdf(it[1])
                refs += REF.findall(it[1])
            elif it[0] == "sql":
                el.append(codigo(it[1].replace("-- 🧱 Solo en Databricks", "-- Solo en Databricks")))
                sal = salidas[nsql] if nsql < len(salidas) else None
                nsql += 1
                if sal and sal["columnas"]:
                    filas = [[en_linea(str(v)) if v is not None else "<i>null</i>" for v in f] for f in sal["filas"]]
                    el.append(P(f"Resultado{'' if sal['total'] <= len(filas) else ' (primeras ' + str(len(filas)) + ' de ' + str(sal['total']) + ' filas)'}:"))
                    el += tabla([en_linea(c) for c in sal["columnas"]], filas)
            elif it[0] == "py":
                el.append(codigo(it[1]))
            elif it[0] == "fig":
                nfig += 1
                destino = tmp / f"f{nfig}.png"
                it[1](destino, *it[3], **it[4])
                el.append(figura(destino, f"Figura {nfig}. {en_linea(it[2])}", 16))
            elif it[0] == "casos":
                tema = it[1][:2].upper() + it[1][2:]
                casos += [(tema, s, v, p) for s, v, p in it[2]]
        el += [CondPageBreak(8 * cm), P(f"{num + 1}. Casos hipotéticos: cuándo sí y cuándo no", "h1"),
               P("Tapa las dos últimas columnas, decide y luego compara.")]
        el += tabla(["Tema", "Situación", "¿Aplica?", "Por qué"],
                    [[en_linea(t), en_linea(s), f"<b>{en_linea(SIMBOLO[v])}</b>", en_linea(p)] for t, s, v, p in casos],
                    anchos=[1.2, 2.7, 0.85, 3.0])
        el += [CondPageBreak(8 * cm), P(f"{num + 2}. Repaso para el examen", "h1")]
        el.append(P("Buenas prácticas", "h2")); el += lista([en_linea(x) for x in self.bien])
        el.append(P("Errores comunes", "h2")); el += lista([en_linea(x) for x in self.mal])
        el.append(P("Consejos para el examen", "h2")); el += lista([en_linea(x) for x in self.tips])
        el.append(caja("examen", "<br/>".join("• " + en_linea(x) for x in self.puntos)))
        el += [CondPageBreak(8 * cm), P(f"{num + 3}. Glosario español-inglés", "h1")]
        el += tabla(["Español", "Inglés", "Definición breve"], [[en_linea(c) for c in f] for f in self.glos], anchos=[1.7, 1.8, 3.4])
        el.append(P(f"{num + 4}. Bibliografía", "h1"))
        vistos, items = set(), []
        for t, u in refs + [("Databricks Certified Data Analyst Associate Exam Guide", GUIA)]:
            if u not in vistos:
                vistos.add(u)
                items.append(f"{en_linea(t)}. <link href='{u}' color='#257de0'>{u}</link>")
        el += lista(items)
        construir(self.ruta("guia_teorica.pdf"), el, f"Bloque {self.n} - {self.titulo}", f"Bloque {self.n} · {self.titulo}")

    def evaluacion(self):
        from evaluacion import balancear, construir_evaluacion
        assert len(self.preguntas) == 25, (self.n, len(self.preguntas))
        construir_evaluacion(balancear(self.preguntas, semilla=100 + self.n), self.ruta("evaluacion"),
                             titulo=f"Bloque {self.n}: {en_linea(self.titulo)}",
                             subtitulo="Evaluación de conocimientos · Databricks Certified Data Analyst Associate",
                             encabezado=f"Bloque {self.n} · {self.titulo}", nota_origen=NOTA)

    def verificar(self):
        """Controles de forma del contenido."""
        assert [e[0] for e in self.ejercicios] == ["m1", "m2", "m3", "d1", "d2", "s1", "s2"], [e[0] for e in self.ejercicios]
        assert len(self.resueltos) == 4 and len(self.glos) >= 5 and len(self.puntos) >= 4
        assert sum(len(i[2]) for i in self.items if i[0] == "casos") >= 6, "pocos casos"
        assert self.bien and self.mal and self.tips
        largas = [l for i in self.items if i[0] in ("sql", "py") for l in i[1].splitlines() if len(l) > 120]
        largas += [l for i in self.items if i[0] in ("sec", "md") for b in re.findall(r"```\w*\n(.*?)```", i[-1], re.S)
                   for l in b.splitlines() if len(l) > 120]
        largas += [l for p in self.preguntas if p.get("codigo") for l in p["codigo"].splitlines() if len(l) > 120]
        assert not largas, ("líneas de código largas", largas)
        # la respuesta correcta no debe delatarse por ser casi siempre la más larga
        mas = sum(len(p["opciones"][0][0]) > 1.25 * max(len(o[0]) for o in p["opciones"][1:]) for p in self.preguntas)
        if mas > 8:
            print(f"⚠️ Bloque {self.n}: en {mas} preguntas la opción correcta es bastante más larga que las demás")
