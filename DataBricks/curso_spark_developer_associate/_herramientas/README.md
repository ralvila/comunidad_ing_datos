# Herramientas (para quienes mantienen el curso)

Los notebooks y PDF del curso se **generan con código**, para poder corregirlos y regenerarlos
fácilmente. Los estudiantes no necesitan esta carpeta.

```bash
python -m venv .venv && source .venv/bin/activate
pip install pyspark==4.0.1 reportlab matplotlib nbformat pandas pyarrow openpyxl

cd _herramientas
python generar_datos.py                      # datos/ (deterministas)
python construir_configuracion.py            # 00_inicio/00_configuracion.ipynb
python construir_bloque_01_notebook.py       # notebook de teoría del bloque 1
python construir_bloque_01_pdf.py            # guía teórica PDF
python construir_bloque_01_evaluacion.py     # evaluación PDF
cd ..
python _herramientas/probar_notebook.py bloque_01_fundamentos_big_data_spark/B01_teoria_fundamentos.ipynb
```

| Archivo | Función |
|---|---|
| `nb.py` | Construye notebooks `.ipynb` compatibles con Databricks. |
| `pdf_estilos.py` | Estilos comunes de los PDF (portada, cajas de tips, tablas, código, figuras). |
| `figuras_bloque_XX.py` | Diagramas del bloque con matplotlib. |
| `probar_notebook.py` | Ejecuta localmente todas las celdas de un notebook con PySpark (prueba automática). |
