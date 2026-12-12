# Herramientas (para quienes mantienen el curso)

Los notebooks y PDF del curso se **generan con código**, para poder corregirlos y regenerarlos
fácilmente. Los estudiantes no necesitan esta carpeta.

```bash
python -m venv .venv && source .venv/bin/activate
pip install pyspark==4.0.1 reportlab matplotlib nbformat "pandas>=2.2,<3" pyarrow openpyxl   # pandas 2.x: lo exige pyspark.pandas (Bloque 19)

cd _herramientas
python generar_datos.py                      # datos/ (deterministas)
python construir_configuracion.py            # 00_inicio/00_configuracion.ipynb
python construir_bloque_01_notebook.py       # notebook de teoría del bloque 1
python construir_bloque_01_pdf.py            # guía teórica PDF
python construir_bloque_01_ejercicios.py     # cuaderno de ejercicios (pistas + comprobaciones)
python construir_bloque_01_evaluacion.py     # evaluación + solucionario PDF
python construir_bloque_02_notebook.py       # bloque 2: teoría
python construir_bloque_02_pdf.py            # bloque 2: guía PDF (usa figuras_bloque_02.py)
python construir_bloque_02_ejercicios.py     # bloque 2: ejercicios
python construir_bloque_02_evaluacion.py     # bloque 2: evaluación + solucionario
python construir_bloque_03_notebook.py       # bloque 3: teoría
python construir_bloque_03_pdf.py            # bloque 3: guía PDF (usa figuras_bloque_03.py)
python construir_bloque_03_ejercicios.py     # bloque 3: ejercicios
python construir_bloque_03_evaluacion.py     # bloque 3: evaluación + solucionario
python construir_bloque_04_notebook.py       # bloque 4: teoría
python construir_bloque_04_pdf.py            # bloque 4: guía PDF (usa figuras_bloque_04.py)
python construir_bloque_04_ejercicios.py     # bloque 4: ejercicios
python construir_bloque_04_evaluacion.py     # bloque 4: evaluación + solucionario
python construir_bloque_05_notebook.py       # bloque 5: teoría
python construir_bloque_05_pdf.py            # bloque 5: guía PDF (usa figuras_bloque_05.py)
python construir_bloque_05_ejercicios.py     # bloque 5: ejercicios
python construir_bloque_05_evaluacion.py     # bloque 5: evaluación + solucionario
python construir_bloque_06_notebook.py       # bloque 6: teoría
python construir_bloque_06_pdf.py            # bloque 6: guía PDF (usa figuras_bloque_06.py)
python construir_bloque_06_ejercicios.py     # bloque 6: ejercicios
python construir_bloque_06_evaluacion.py     # bloque 6: evaluación + solucionario
python construir_bloque_07_notebook.py       # bloque 7: teoría
python construir_bloque_07_pdf.py            # bloque 7: guía PDF (usa figuras_bloque_07.py)
python construir_bloque_07_ejercicios.py     # bloque 7: ejercicios
python construir_bloque_07_evaluacion.py     # bloque 7: evaluación + solucionario
python construir_bloque_08_notebook.py       # bloque 8: teoría
python construir_bloque_08_pdf.py            # bloque 8: guía PDF (usa figuras_bloque_08.py)
python construir_bloque_08_ejercicios.py     # bloque 8: ejercicios
python construir_bloque_08_evaluacion.py     # bloque 8: evaluación + solucionario
python construir_bloque_09_notebook.py       # bloque 9: teoría
python construir_bloque_09_pdf.py            # bloque 9: guía PDF (usa figuras_bloque_09.py)
python construir_bloque_09_ejercicios.py     # bloque 9: ejercicios
python construir_bloque_09_evaluacion.py     # bloque 9: evaluación + solucionario
python construir_bloque_10_notebook.py       # bloque 10: teoría
python construir_bloque_10_pdf.py            # bloque 10: guía PDF (usa figuras_bloque_10.py)
python construir_bloque_10_ejercicios.py     # bloque 10: ejercicios
python construir_bloque_10_evaluacion.py     # bloque 10: evaluación + solucionario
python construir_bloque_11_notebook.py       # bloque 11: teoría
python construir_bloque_11_pdf.py            # bloque 11: guía PDF (usa figuras_bloque_11.py)
python construir_bloque_11_ejercicios.py     # bloque 11: ejercicios
python construir_bloque_11_evaluacion.py     # bloque 11: evaluación + solucionario
python construir_bloque_12_notebook.py       # bloque 12: teoría
python construir_bloque_12_pdf.py            # bloque 12: guía PDF (usa figuras_bloque_12.py)
python construir_bloque_12_ejercicios.py     # bloque 12: ejercicios
python construir_bloque_12_evaluacion.py     # bloque 12: evaluación + solucionario
python construir_bloque_13_notebook.py       # bloque 13: teoría
python construir_bloque_13_pdf.py            # bloque 13: guía PDF (usa figuras_bloque_13.py)
python construir_bloque_13_ejercicios.py     # bloque 13: ejercicios
python construir_bloque_13_evaluacion.py     # bloque 13: evaluación + solucionario
python construir_bloque_14_notebook.py       # bloque 14: teoría
python construir_bloque_14_pdf.py            # bloque 14: guía PDF (usa figuras_bloque_14.py)
python construir_bloque_14_ejercicios.py     # bloque 14: ejercicios
python construir_bloque_14_evaluacion.py     # bloque 14: evaluación + solucionario
python construir_bloque_15_notebook.py       # bloque 15: teoría
python construir_bloque_15_pdf.py            # bloque 15: guía PDF (usa figuras_bloque_15.py)
python construir_bloque_15_ejercicios.py     # bloque 15: ejercicios
python construir_bloque_15_evaluacion.py     # bloque 15: evaluación + solucionario
python construir_bloque_16_notebook.py       # bloque 16: teoría
python construir_bloque_16_pdf.py            # bloque 16: guía PDF (usa figuras_bloque_16.py)
python construir_bloque_16_ejercicios.py     # bloque 16: ejercicios
python construir_bloque_16_evaluacion.py     # bloque 16: evaluación + solucionario
python construir_bloque_17_notebook.py       # bloque 17: teoría
python construir_bloque_17_pdf.py            # bloque 17: guía PDF (usa figuras_bloque_17.py)
python construir_bloque_17_ejercicios.py     # bloque 17: ejercicios
python construir_bloque_17_evaluacion.py     # bloque 17: evaluación + solucionario
python construir_bloque_18_notebook.py       # bloque 18: teoría
python construir_bloque_18_pdf.py            # bloque 18: guía PDF (usa figuras_bloque_18.py)
python construir_bloque_18_ejercicios.py     # bloque 18: ejercicios
python construir_bloque_18_evaluacion.py     # bloque 18: evaluación + solucionario
python construir_bloque_19_notebook.py       # bloque 19: teoría
python construir_bloque_19_pdf.py            # bloque 19: guía PDF (usa figuras_bloque_19.py)
python construir_bloque_19_ejercicios.py     # bloque 19: ejercicios
python construir_bloque_19_evaluacion.py     # bloque 19: evaluación + solucionario
python construir_bloque_20_notebook.py       # bloque 20: teoría
python construir_bloque_20_pdf.py            # bloque 20: guía PDF (usa figuras_bloque_20.py)
python construir_bloque_20_ejercicios.py     # bloque 20: ejercicios
python construir_bloque_20_evaluacion.py     # bloque 20: evaluación + solucionario
python construir_bloque_21_notebook.py       # bloque 21: teoría
python construir_bloque_21_pdf.py            # bloque 21: guía PDF (usa figuras_bloque_21.py)
python construir_bloque_21_ejercicios.py     # bloque 21: ejercicios
python construir_bloque_21_evaluacion.py     # bloque 21: evaluación + solucionario
python construir_bloque_22_simulacros.py     # bloque 22: simulacros A y B + solucionarios (preguntas_simulacro_a/b.py)
python construir_bloque_22_notebook.py       # bloque 22: notebook de verificación de los simulacros
python construir_bloque_22_pdf.py            # bloque 22: guía del examen (usa figuras_bloque_22.py)
python construir_tutorial_free_edition.py    # 00_inicio/Tutorial_Databricks_Free_Edition.pdf
python construir_examen_final.py             # examen_final/ (45 preguntas EN/ES + solucionario)
cd ..
python _herramientas/probar_notebook.py bloque_01_fundamentos_big_data_spark/B01_teoria_fundamentos.ipynb
```

| Archivo | Función |
|---|---|
| `nb.py` | Construye notebooks `.ipynb` compatibles con Databricks. |
| `codigo_configuracion.py` | Celda de configuración que se incrusta al inicio de cada notebook (define `RUTA_DATOS`). |
| `evaluacion.py` | Genera evaluación + solucionario (soporta preguntas bilingües y explicación por opción). |
| `pruebas/` | Pruebas de mantenimiento (por ejemplo, valida las comprobaciones de los ejercicios con soluciones de referencia; no compartir con estudiantes). |
| `pdf_estilos.py` | Estilos comunes de los PDF (portada, cajas de tips, tablas, código, figuras y notas al pie con `{{nota: ...}}`). |
| `figuras_bloque_XX.py` | Diagramas del bloque con matplotlib. |
| `probar_notebook.py` | Ejecuta localmente todas las celdas de un notebook con PySpark (prueba automática). |
