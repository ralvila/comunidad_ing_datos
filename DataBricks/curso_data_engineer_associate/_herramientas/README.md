# Herramientas (para quienes mantienen el curso)

Los notebooks y PDF del curso se **generan con código**, para poder corregirlos y regenerarlos
fácilmente. Los estudiantes no necesitan esta carpeta.

```bash
python -m venv .venv && source .venv/bin/activate
pip install pyspark==4.0.1 delta-spark==4.0.0 reportlab matplotlib nbformat "pandas>=2.2,<3" pyarrow

cd _herramientas
python generar_datos.py                      # datos/ (deterministas, semilla 2026)
python construir_configuracion.py            # 00_inicio/00_configuracion.ipynb
python construir_tutorial_free_edition.py    # 00_inicio/Tutorial_Databricks_Free_Edition.pdf
python construir_bloque_01_notebook.py       # notebook de teoría del bloque 1
python construir_bloque_01_pdf.py            # guía teórica PDF (usa figuras_bloque_01.py)
python construir_bloque_01_ejercicios.py     # cuaderno de ejercicios (pistas + comprobaciones)
python construir_bloque_01_evaluacion.py     # evaluación + solucionario PDF
# ... lo mismo para los bloques 02 a 24
python construir_bloque_25_simulacros.py     # simulacros A, B y C + solucionarios (preguntas_simulacro_*.py)
python construir_bloque_25_notebook.py       # notebook de verificación de los simulacros A y B
python construir_bloque_25_pdf.py            # guía del examen (usa figuras_bloque_25.py)
```

## Módulos compartidos

| Archivo | Contenido |
|---|---|
| `codigo_configuracion.py` | Celda de configuración que llevan todos los notebooks (`RUTA_DATOS`, `RUTA_LANDING`, `tabla()`) |
| `codigo_bloques.py` | Celdas de preparación de cada bloque |
| `comun.py` | Referencias, `comprobar()` y la clase que arma los ejercicios con huellas SHA-256 |
| `nb.py`, `pdf_estilos.py`, `evaluacion.py`, `figuras_comun.py` | Constructores de notebooks, PDF, evaluaciones y diagramas |

## Pruebas

```bash
cd ..   # raíz del curso
python _herramientas/probar_notebook.py bloque_04_tablas_vistas/B04_teoria_tablas_vistas.ipynb   # en local
bash _herramientas/probar_resuelto.sh 04 bloque_04_tablas_vistas      # ejercicios con soluciones de referencia
bash _herramientas/calcular_valores.sh 04 bloque_04_tablas_vistas     # recalcula los valores esperados
# En Databricks (variables DATABRICKS_HOST y DATABRICKS_TOKEN): sube datos y notebooks y los ejecuta en serverless
python _herramientas/probar_en_databricks.py [--resolver] bloque_04_tablas_vistas/B04_ejercicios.ipynb
```

Las soluciones de referencia de los cuadernos de ejercicios están en `pruebas/` y **no** deben compartirse con los
estudiantes.
