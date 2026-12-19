"""Prueba de mantenimiento: rellena B19_ejercicios con soluciones de referencia. NO compartir con estudiantes."""
import sys

from _resolver_comun import resolver

SOL = [
'''t = importar_transformaciones()
r = t.limpiar_pedidos(pedidos_crudos())
esp = spark.createDataFrame([(1, "ana@correo.com", "Bogotá", 120.0), (2, "luis@correo.com", "Medellín", 80.5),
                             (4, "sol@correo.com", "Cali", 40.25)], "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE")
assertDataFrameEqual(r, esp)
resultado_m1 = (r.count(), tuple(sorted(x.email for x in r.collect())))''',
'''def es_igual(a, b, **op):
    try:
        assertDataFrameEqual(a, b, **op)
        return True
    except PySparkAssertionError:
        return False
esq = "id INT, v DOUBLE"
base = spark.createDataFrame([(1, 10.0), (2, 20.0)], esq)
otro = spark.createDataFrame([(2, 20.0), (1, 10.0)], esq)
resultado_m2 = (es_igual(base, otro), es_igual(base.orderBy("id"), otro, checkRowOrder=True),
                es_igual(base, spark.createDataFrame([(1, 10.000001), (2, 20.0)], esq)),
                es_igual(base, spark.createDataFrame([(1, 10.1), (2, 20.0)], esq)))''',
'''t = importar_transformaciones()
contrato = spark.createDataFrame([], "ciudad STRING, total DOUBLE, pedidos BIGINT").schema
a = t.total_por_ciudad(t.limpiar_pedidos(pedidos_crudos()))
def cumple(s):
    try:
        assertSchemaEqual(s, contrato)
        return True
    except PySparkAssertionError:
        return False
resultado_m3 = (cumple(a.schema), cumple(a.withColumn("pedidos", F.col("pedidos").cast("int")).schema),
                cumple(a.select("pedidos", "ciudad", "total").schema))''',
'''prueba = """
import pytest
from pyspark.testing import assertDataFrameEqual
from transformaciones import con_impuesto

@pytest.mark.parametrize("tasa, esperado", [(0.0, 100.0), (0.19, 119.0), (0.5, ESPERADO)])
def test_impuesto_param(spark, tasa, esperado):
    df = spark.createDataFrame([(100.0,)], "monto DOUBLE").transform(con_impuesto(tasa))
    assert df.first().monto_con_impuesto == esperado
"""
escribir("test_impuesto_param.py", prueba.replace("ESPERADO", "151.0"))
c1 = ejecutar_pytest("-k", "impuesto_param")
escribir("test_impuesto_param.py", prueba.replace("ESPERADO", "150.0"))
resultado_d1 = (c1, ejecutar_pytest("-k", "impuesto_param"))''',
'''nuevo = """

def marcar_vip(umbral):
    def _aplicar(df):
        return df.withColumn("vip", F.col("monto") >= umbral)
    return _aplicar
"""
escribir("transformaciones.py", TRANSFORMACIONES + nuevo)
escribir("test_vip.py", """
from transformaciones import marcar_vip

def test_vip(spark):
    df = spark.createDataFrame([(100.0,), (10.0,)], "monto DOUBLE").transform(marcar_vip(50))
    assert sorted(r.vip for r in df.collect()) == [False, True]
""")
codigo = ejecutar_pytest("-k", "vip")
t = importar_transformaciones()
vip = pedidos_crudos().transform(t.limpiar_pedidos).transform(t.marcar_vip(80)).filter("vip").count()
resultado_d2 = (codigo, vip)''',
'''t = importar_transformaciones()
contrato = spark.createDataFrame([], "ciudad STRING, total DOUBLE, pedidos BIGINT").schema
buena = t.total_por_ciudad(t.limpiar_pedidos(pedidos_crudos()))
esperado = buena.collect()
def verificar_tabla(nombre, esperado, contrato):
    df, fallos = spark.table(nombre), []
    for n, f in (("esquema", lambda: assertSchemaEqual(df.schema, contrato)),
                 ("contenido", lambda: assertDataFrameEqual(df, esperado))):
        try:
            f()
        except PySparkAssertionError:
            fallos.append(n)
    if df.count() == 0:
        fallos.append("no_vacia")
    return tuple(fallos)
buena.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(TABLA_SALIDA)
f1 = verificar_tabla(TABLA_SALIDA, esperado, contrato)
(buena.withColumn("total", F.col("total").cast("string")).write.mode("overwrite")
 .option("overwriteSchema", "true").saveAsTable(TABLA_SALIDA))
resultado_s1 = (f1, verificar_tabla(TABLA_SALIDA, esperado, contrato))''',
'''escribir("transformaciones.py", TRANSFORMACIONES)
escribir("test_nulos.py", """
from transformaciones import limpiar_pedidos
ESQ = "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE"

def test_nulos_monto(spark):
    assert limpiar_pedidos(spark.createDataFrame([(1, "a@x.com", "cali", None)], ESQ)).count() == 0

def test_nulos_email(spark):
    r = limpiar_pedidos(spark.createDataFrame([(1, None, "cali", 5.0)], ESQ)).collect()
    assert len(r) == 1 and r[0].email is None
""")
codigo = ejecutar_pytest(archivo="test_nulos.py")
t = importar_transformaciones()
esq = "id_pedido INT, email STRING, ciudad STRING, monto DOUBLE"
n = t.limpiar_pedidos(spark.createDataFrame([(1, "a@x.com", "cali", None)], esq)).count()
e = t.limpiar_pedidos(spark.createDataFrame([(1, None, "cali", 5.0)], esq)).collect()
resultado_s2 = (codigo, n, len(e) == 1 and e[0].email is None)''',
]

if __name__ == "__main__":
    resolver(sys.argv[1], SOL)
