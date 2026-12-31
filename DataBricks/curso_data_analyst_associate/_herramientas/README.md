# Herramientas (para mantener el curso)

Los notebooks y PDF **se generan con código**. Para corregir algo, edita la fuente y vuelve a generar; no edites el resultado.

```bash
python -m venv .venv && source .venv/bin/activate      # requiere Java 17 o 21
pip install pyspark==4.0.1 delta-spark==4.0.0 reportlab matplotlib nbformat
python construir.py 5            # genera y prueba el bloque 5 (sin número: todos)
python construir_simulacros.py   # bloque 20
python construir_inicio.py       # 00_inicio y todos los README
```

| Archivo | Contenido |
|---|---|
| `contenido/bNN.py` | Todo el bloque NN: teoría, casos, ejercicios con su solución y preguntas |
| `contenido/simulacros/` | Preguntas de los simulacros A, B y C |
| `bloque.py` | Convierte un bloque en notebooks y PDF |
| `configuracion.py` | Celdas iniciales, datos de Tienda Andina y comprobación de ejercicios |
| `construir.py` | Ejecuta la teoría, calcula los resultados, comprueba los ejercicios con y sin solución y escribe los PDF |
| `marcado.py`, `pdf_estilos.py`, `evaluacion.py`, `figuras*.py`, `nb.py` | Formato |

⚠️ `contenido/` incluye las **soluciones** de los ejercicios.
