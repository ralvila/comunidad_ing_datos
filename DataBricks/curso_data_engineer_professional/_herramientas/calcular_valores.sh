#!/bin/bash
# Calcula VALORES de un cuaderno de ejercicios con las soluciones de referencia, actualiza el constructor,
# regenera el cuaderno y lo vuelve a probar (ahora con comprobaciones estrictas).
# Uso (desde la raíz del curso): bash _herramientas/calcular_valores.sh 02 bloque_02_computo
set -e
B=$1; D=$2
python _herramientas/construir_bloque_${B}_ejercicios.py > /dev/null
CALCULAR_VALORES=1 python _herramientas/pruebas/resolver_ejercicios_b$B.py $D/B${B}_ejercicios.ipynb > /dev/null
cp /tmp/B${B}_ejercicios_resuelto.ipynb $D/_tmp.ipynb
LINEA=$(python _herramientas/probar_notebook.py $D/_tmp.ipynb 2>/dev/null | grep '^VALORES =' | sed 's/^VALORES = //')
rm -f $D/_tmp.ipynb
python _herramientas/actualizar_valores.py $B "$LINEA" > /dev/null
python _herramientas/construir_bloque_${B}_ejercicios.py > /dev/null
bash _herramientas/probar_resuelto.sh $B $D
