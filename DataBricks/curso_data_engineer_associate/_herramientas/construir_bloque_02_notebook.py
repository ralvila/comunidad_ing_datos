"""Construye el notebook de teoría del Bloque 2 · Cómputo y buenas prácticas de clusters."""
from pathlib import Path

from codigo_bloques import PREP_B02
from codigo_configuracion import CODIGO_CONFIG, MD_CONFIG
from comun import DBX, GUIA, refs, sup
from nb import Notebook

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bloque_02_computo" / "B02_teoria_computo.ipynb"

nb = Notebook()
nb.md(f"""
# Bloque 2 · Cómputo en Databricks y buenas prácticas de clusters

**Curso:** Preparación para *Databricks Certified Data Engineer Associate*
**Nivel:** Inicial (requiere el Bloque 1)
**Tiempo estimado:** 2,5 horas

> 📖 Los números en superíndice, como <sup>[1]</sup>, llevan a la lista **"Para profundizar"**.

---

## 🎯 Objetivos del bloque

1. Distinguir los tipos de cómputo: **serverless** (notebooks, jobs, pipelines), **clusters clásicos**
   (*all-purpose* y *jobs compute*), **SQL warehouses** e **instance pools**.
2. Explicar las opciones de un cluster clásico: **Databricks Runtime**, **modo de acceso** (*standard* y
   *dedicated*), **autoescalado**, **auto-terminación**, **Photon**, instancias *spot*, **políticas**.
3. Entender el modelo de costos (**DBU**) y por qué *jobs compute* y serverless cuestan distinto.
4. **Elegir** el cómputo adecuado para cada carga de trabajo (objetivo 1.2 del examen).
5. Conocer los límites del cómputo serverless que afectan a tu código.

## 🧭 Relación con el examen

* Sección **1 · Databricks Intelligence Platform (6 %)**, objetivo 1.2: *características, limitaciones, modelos de
  costo y elección del servicio de cómputo según la carga de trabajo*.
* Prepara la sección **6 · Troubleshooting, Monitoring and Optimization (10 %)**: fallos de arranque de clusters,
  conflictos de bibliotecas y memoria (se profundiza en el Bloque 20).

Guía oficial: [Exam Guide, agosto 2026]({GUIA}).

> ℹ️ En **Free Edition** solo hay cómputo serverless. Las secciones sobre clusters clásicos usan la teoría y
> definiciones en JSON (como las que envía la interfaz o la API), sin crear clusters reales.

## 📚 Contenido

1. Preparación del entorno
2. ¿Qué es el "cómputo" en Databricks?
3. Cómputo serverless
4. Clusters clásicos: all-purpose y jobs compute
5. Opciones de un cluster clásico
6. SQL warehouses
7. Instance pools y políticas de cómputo
8. Costos: DBU y cómo ahorrar
9. Cómo elegir el cómputo
10. Buenas prácticas, malas prácticas y tips para el examen
11. Ejercicios con soluciones explicadas
12. Resumen
""")

nb.md("## 1. Preparación del entorno")
nb.md(MD_CONFIG)
nb.code(CODIGO_CONFIG)
nb.code(PREP_B02)

nb.md(f"""
## 2. ¿Qué es el "cómputo" en Databricks?

El **cómputo** (*compute*){sup(1)} son las máquinas que ejecutan tu código: leen los archivos del almacenamiento de
objetos, los procesan con Spark (o con Photon) y escriben el resultado. Recuerda del Bloque 1 que **los datos no
viven en el cómputo**: puedes apagarlo, cambiarlo o borrarlo sin perder tablas.

| Familia | Quién gestiona las máquinas | Para qué |
|---|---|---|
| **Serverless** | Databricks (en su cuenta) | Notebooks, Jobs, pipelines y SQL warehouses sin configurar nada |
| **Clásico** | Tú (en tu cuenta de la nube) | Clusters *all-purpose* (interactivos) y *jobs compute* (para Jobs) con configuración a medida |
| **SQL warehouses** | Serverless o clásico | Consultas SQL, dashboards y herramientas de BI |

Veamos en qué cómputo se ejecuta este notebook:
""" + refs([(1, "Compute", DBX + "compute/")]))
nb.code('''
print("Spark:", spark.version)
print("DATABRICKS_RUNTIME_VERSION:", os.environ.get("DATABRICKS_RUNTIME_VERSION", "(no estamos en Databricks)"))
for clave in ["spark.sql.shuffle.partitions", "spark.sql.adaptive.enabled", "spark.databricks.clusterUsageTags.clusterId"]:
    print(f"{clave:48} = {leer_conf(clave)}")
''')
nb.md("""
> 💡 En **serverless** muchas configuraciones de Spark no están disponibles o no se pueden cambiar: Databricks las
> ajusta por ti. Por eso usamos `leer_conf`, que no falla si una clave no existe.
""")

nb.md(f"""
## 3. Cómputo serverless

Con **serverless**{sup(2)} Databricks mantiene una flota de máquinas lista y te asigna capacidad en segundos. No eliges
tipo de máquina, ni número de workers, ni versión de runtime: solo escribes código.

| Variante | Se usa para | Detalles |
|---|---|---|
| **Serverless para notebooks** | Trabajo interactivo en Python y SQL | Botón **Connect → Serverless**. Escala automáticamente |
| **Serverless para jobs** | Tareas de Lakeflow Jobs | Modo **Performance optimized** (por defecto, arranque rápido) o **Standard** (arranque de 4-6 min, menos DBU) |
| **Serverless para pipelines** | Lakeflow Spark Declarative Pipelines | Escalado automático y modo de rendimiento similar |
| **SQL warehouse serverless** | Databricks SQL, dashboards, BI | Arranque en segundos, Photon incluido |

**Entornos (*environments*).** En serverless, las bibliotecas se declaran en el panel **Environment** del notebook o
en el `environment` de la tarea, y se elige una **versión de entorno** (*environment version*) para que las
ejecuciones sean reproducibles. `%pip install` funciona, pero solo dura la sesión.

### Limitaciones que afectan a tu código{sup(3)}

| Limitación | Qué hacer |
|---|---|
| Solo **Spark Connect**: no hay `spark.sparkContext` ni API de RDD | Usa la API de DataFrames |
| Sin **Spark UI** clásica | Usa el **Query profile** |
| Sin vistas temporales **globales** (`global_temp`) | Vistas temporales de sesión o tablas |
| Streaming: solo `trigger(availableNow=True)` (o `once`) | No uses `processingTime` ni `continuous` |
| La mayoría de las configuraciones de Spark no se pueden cambiar | Deja que Databricks optimice |
| Sin init scripts, bibliotecas de cluster, pools ni políticas de cómputo | Declara dependencias en el entorno |
| R y Scala no soportados en notebooks | Python y SQL |
| ANSI SQL activado y zona horaria UTC por defecto | Los *casts* inválidos lanzan error |

> 💡 **Para el examen:** serverless = arranque rápido, sin administración, escalado automático y se paga solo por
> el uso. Es la recomendación por defecto de Databricks para la mayoría de las cargas nuevas.
""" + refs([(2, "Serverless compute", DBX + "compute/serverless/"),
            (3, "Serverless compute limitations", DBX + "compute/serverless/limitations"),
            (4, "Run Lakeflow Jobs with serverless compute", DBX + "jobs/run-serverless-jobs")]))
nb.code('''
# En serverless no hay sparkContext (Spark Connect). Comprobémoslo sin romper el notebook:
try:
    sc = spark.sparkContext
    print("sparkContext disponible → cómputo clásico o Spark local. defaultParallelism =", sc.defaultParallelism)
except Exception as e:
    print("sparkContext NO disponible → serverless / Spark Connect:", type(e).__name__)
''')

nb.md(f"""
## 4. Clusters clásicos: *all-purpose* y *jobs compute*

Un **cluster** clásico es un conjunto de máquinas virtuales en tu nube: un **driver** (coordina) y **workers** (ejecutan
tareas){sup(5)}. Hay dos usos:

| | **All-purpose compute** | **Jobs compute** |
|---|---|---|
| Se crea | A mano (UI, API, CLI) | Automáticamente al iniciar un Job |
| Se apaga | Por auto-terminación o a mano | Al terminar el Job |
| Uso | Trabajo **interactivo** y colaborativo en notebooks | **Producción**: tareas programadas |
| Costo por DBU | **Más alto** | **Más bajo** |
| Compartido | Sí, varios usuarios y notebooks | No, aislado para ese Job |

> ⚠️ **Mala práctica clásica del examen:** ejecutar Jobs de producción en un cluster all-purpose que queda encendido.
> Es más caro (tarifa all-purpose + horas ociosas) y mezcla cargas. Usa *jobs compute* o serverless para jobs.
""" + refs([(5, "Classic compute overview", DBX + "compute/use-compute")]))

nb.md(f"""
## 5. Opciones de un cluster clásico

Así se ve la definición de un cluster en la API (lo mismo que llenas en la interfaz **Compute → Create compute**):
""")
nb.code('''
cluster_interactivo = {
    "cluster_name": "equipo-datos-interactivo",
    "spark_version": "18.0.x-scala2.13",          # Databricks Runtime 18 LTS (elige una versión LTS)
    "node_type_id": "i3.xlarge",                   # tipo de máquina de driver y workers
    "autoscale": {"min_workers": 2, "max_workers": 8},
    "autotermination_minutes": 30,                 # se apaga tras 30 min sin actividad
    "data_security_mode": "USER_ISOLATION",        # modo de acceso "standard" (compartido, con Unity Catalog)
    "runtime_engine": "PHOTON",                    # motor vectorizado
    "aws_attributes": {"availability": "SPOT_WITH_FALLBACK", "first_on_demand": 1},  # driver bajo demanda
    "policy_id": "ABC123",                         # política que limita las opciones
}
print(json.dumps(cluster_interactivo, indent=2))
''')
nb.md(f"""
| Opción | Qué es | Recomendación{sup(6)} |
|---|---|---|
| **Databricks Runtime** (`spark_version`) | Versión de Spark + bibliotecas + mejoras de Databricks. Variante **ML** con bibliotecas de ML | La última **LTS** (soporte largo). ML runtime solo si haces ML |
| **Modo de acceso** (`data_security_mode`) | **Standard** (antes *shared*): varios usuarios, aislamiento con Lakeguard, Unity Catalog. **Dedicated** (antes *single user*): un usuario o grupo | **Standard** para casi todo; *dedicated* si necesitas RDD, R, GPU o ML runtime |
| **Autoescalado** | Databricks añade o quita workers entre un mínimo y un máximo según la carga | Actívalo en cargas variables; fija un máximo para controlar costos |
| **Auto-terminación** | Apaga el cluster tras N minutos sin actividad | Siempre en clusters all-purpose |
| **Photon** | Motor vectorizado en C++ compatible con la API de Spark | Muy útil en SQL/DataFrames con *joins*, agregaciones y escaneos grandes |
| **Instancias spot** | Máquinas sobrantes de la nube, más baratas, que pueden ser reclamadas | Workers en spot y driver bajo demanda para cargas tolerantes |
| **Tamaño de los nodos** | Más nodos pequeños o menos nodos grandes | ETL complejo con muchos *joins*: menos workers y más grandes (menos *shuffle* por red) |
| **Single node** | Solo driver, sin workers | Exploración, cargas pequeñas, ML en una máquina |

> 🧮 **Dato útil:** dos workers de 16 cores y 128 GB tienen la misma capacidad total que ocho workers de 4 cores y
> 32 GB. La diferencia está en el *shuffle* (menos tráfico de red con menos nodos) y en la tolerancia a fallos (más
> nodos = perder uno duele menos).

### Problemas típicos con clusters clásicos (adelanto del Bloque 20)

| Síntoma | Causa probable |
|---|---|
| El cluster no arranca: *cloud provider launch failure*, *insufficient capacity* | Falta de capacidad de ese tipo de instancia en la zona, cuota de la nube agotada, permisos de red |
| `ModuleNotFoundError` o errores tras instalar una biblioteca | Conflicto de versiones con las bibliotecas del runtime; versión no fijada |
| `OutOfMemoryError`, *executor lost*, *spill* excesivo | Particiones demasiado grandes, `collect()` de muchos datos al driver, nodos con poca memoria |
""" + refs([(6, "Compute configuration recommendations", DBX + "compute/cluster-config-best-practices"),
            (7, "Access modes", DBX + "compute/access-mode-limitations")]))

nb.md(f"""
## 6. SQL warehouses

Un **SQL warehouse**{sup(8)} es cómputo optimizado para SQL (con Photon), usado por el **SQL Editor**, los
**dashboards**, **Genie**, las **alertas** y herramientas externas de BI (Power BI, Tableau) por JDBC/ODBC.

| Tipo | Dónde corre | Arranque | Características |
|---|---|---|---|
| **Serverless** | Cuenta de Databricks | Segundos | Recomendado. Escalado inteligente, Photon, *predictive I/O* |
| **Pro** | Tu cuenta de la nube | Minutos | Photon y funciones avanzadas, pero gestionado en tu red |
| **Classic** | Tu cuenta de la nube | Minutos | Funciones básicas |

* **Tamaño** (*cluster size*): de 2X-Small a 4X-Large; un tamaño mayor reduce la latencia de cada consulta.
* **Escalado** (*min/max clusters*): más clusters del mismo tamaño para atender **más consultas concurrentes**.
* **Auto stop**: se detiene tras minutos sin consultas.

> 💡 **Para el examen:** ¿consultas lentas? → **sube el tamaño**. ¿Muchos usuarios a la vez y consultas en cola? →
> **aumenta el máximo de clusters** (escalado horizontal).
""" + refs([(8, "SQL warehouses", DBX + "compute/sql-warehouse/")]))
nb.code('''
# Listamos los SQL warehouses del workspace con el SDK de Databricks (preinstalado en Databricks).
if EN_DATABRICKS:
    try:
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()
        for wh in w.warehouses.list():
            print(f"🏭 {wh.name} | tamaño: {wh.cluster_size} | serverless: {wh.enable_serverless_compute} | "
                  f"estado: {wh.state.value if wh.state else '?'} | auto stop: {wh.auto_stop_mins} min")
    except Exception as e:
        print("No se pudieron listar los warehouses:", type(e).__name__, str(e)[:120])
else:
    print("En local no hay SQL warehouses. En Free Edition verás el 'Serverless Starter Warehouse' (2X-Small).")
''')

nb.md(f"""
## 7. Instance pools y políticas de cómputo

* **Instance pools**{sup(9)}: un conjunto de máquinas **ya encendidas y en espera**. Los clusters que usan el pool
  toman máquinas de ahí y arrancan mucho más rápido. Pagas a la nube las máquinas ociosas del pool, pero no DBU
  mientras no se usan. Útiles para Jobs frecuentes y cortos con cómputo clásico.
* **Políticas de cómputo** (*compute policies*){sup(10)}: reglas en JSON que **limitan** qué puede configurar un
  usuario (tipos de nodo, número máximo de workers, auto-terminación obligatoria, etiquetas de costo). Hay políticas
  predefinidas: *Personal Compute*, *Shared Compute*, *Power User Compute* y *Job Compute*.

```json
{{
  "autotermination_minutes": {{"type": "range", "maxValue": 60, "defaultValue": 30}},
  "autoscale.max_workers":   {{"type": "range", "maxValue": 10}},
  "custom_tags.equipo":      {{"type": "fixed", "value": "ingenieria-datos"}}
}}
```

> ℹ️ Pools y políticas son de **cómputo clásico**. En serverless no aplican; para atribuir costos se usan
> **políticas de uso serverless** (*serverless usage policies*) con etiquetas.
""" + refs([(9, "Pool configuration reference", DBX + "compute/pools"),
            (10, "Create and manage compute policies", DBX + "admin/clusters/policies")]))

nb.md(f"""
## 8. Costos: DBU y cómo ahorrar

Databricks factura en **DBU** (*Databricks Unit*){sup(11)}: una unidad de capacidad de procesamiento por hora. El
precio por DBU depende del **tipo de cómputo** (all-purpose > jobs), de la nube, la región y el plan.

* **Cómputo clásico**: pagas **DBU a Databricks** + **las máquinas a tu proveedor de nube**.
* **Serverless**: pagas solo DBU (el precio incluye la infraestructura) y **solo mientras se usa**.

Costo de una ejecución clásica ≈ `DBU por hora del cluster × horas × precio por DBU` + costo de las VMs.

Con las **tarifas ficticias** de la preparación, comparemos un Job diario de 1 hora en un cluster de 10 DBU/h:
""" + refs([(11, "Databricks pricing", "https://www.databricks.com/product/pricing")]))
nb.code('''
def costo_mensual(dbu_por_hora, horas_por_dia, tipo, dias=30):
    return round(dbu_por_hora * horas_por_dia * dias * TARIFA_DBU[tipo], 2)


print("Job en jobs compute        :", costo_mensual(10, 1, "jobs"), "USD/mes en DBU (+ VMs)")
print("Job en all-purpose         :", costo_mensual(10, 1, "all_purpose"), "USD/mes en DBU (+ VMs)")
print("All-purpose olvidado 24 h  :", costo_mensual(10, 24, "all_purpose"), "USD/mes en DBU (+ VMs) 😱")
''')
nb.md("""
### Palancas de ahorro

1. **Jobs compute o serverless** para producción, nunca all-purpose.
2. **Auto-terminación** corta en clusters interactivos.
3. **Autoescalado** con un máximo razonable.
4. **Spot** para workers en cargas tolerantes a interrupciones.
5. **Serverless Standard** (en lugar de *performance optimized*) para Jobs que pueden esperar unos minutos al
   arrancar.
6. **Etiquetas** (*tags*) y **tablas del sistema** de facturación (`system.billing.usage`) para saber quién gasta.
""")

nb.md("""
## 9. Cómo elegir el cómputo

| Carga de trabajo | Cómputo recomendado | Por qué |
|---|---|---|
| Exploración interactiva en notebooks | Serverless para notebooks (o all-purpose *standard* compartido) | Arranque rápido, sin administrar |
| Job ETL programado (batch) | Serverless para jobs, o *jobs compute* clásico | Se paga solo la ejecución, aislado |
| Job batch que puede esperar unos minutos | Serverless **Standard** | Menos DBU |
| Pipeline declarativo (Lakeflow) | Serverless para pipelines | Escalado automático |
| Dashboards y BI, muchos usuarios SQL | **SQL warehouse serverless** | Photon, concurrencia, arranque rápido |
| Código con RDD, R, Scala, GPU o ML runtime | Cluster clásico **dedicated** | Serverless y *standard* no lo soportan |
| Bibliotecas nativas o init scripts obligatorios | Cluster clásico | Serverless no admite init scripts |
| Jobs muy cortos y frecuentes en clásico | Jobs compute con **instance pool** | Arranque más rápido |
| Streaming continuo de baja latencia | Cluster clásico (o pipeline continuo) | Serverless solo admite `availableNow` en notebooks/jobs |

Esta lógica se puede escribir como una función (ejercicio 4).
""")

nb.md("""
## 10. Buenas prácticas, malas prácticas y tips para el examen

### ✅ Buenas prácticas

* Serverless por defecto; cómputo clásico solo cuando hay una razón (RDD, R, GPU, init scripts, red privada).
* Producción en *jobs compute* o serverless; all-purpose solo para trabajo interactivo.
* Runtime **LTS** reciente; versiones de bibliotecas **fijadas**; dependencias en el entorno o con `%pip`.
* Auto-terminación siempre activa en all-purpose; autoescalado con un máximo.
* Políticas de cómputo para limitar opciones y etiquetar costos.

### ❌ Malas prácticas

* Un cluster all-purpose gigante encendido 24/7 para todo.
* Fijar a mano configuraciones como `spark.executor.memory` sin necesidad.
* Instalar bibliotecas sin versión (el Job se rompe cuando sale una versión nueva).
* Usar el ML runtime "por si acaso": instala muchas bibliotecas que pueden chocar con las tuyas.

### 💡 Tips para el examen

* **All-purpose** = interactivo, más caro por DBU; **jobs compute** = se crea y se destruye con el Job, más barato.
* **Serverless**: arranque en segundos, sin administración, pago por uso; solo Spark Connect (sin RDD).
* **Standard** (antes *shared*) vs **dedicated** (antes *single user*).
* **SQL warehouse**: tamaño → latencia de cada consulta; número de clusters → concurrencia.
* **Pools** = máquinas en espera para arrancar más rápido. **Políticas** = límites a la configuración.
* **Photon** acelera SQL y DataFrames (joins, agregaciones, escaneos); no acelera RDD ni UDF de Python.
""")

nb.md("## 11. Ejercicios con soluciones explicadas")
nb.md("""
### 🟢 Ejercicio 1 (fácil) · Inspeccionar el cómputo

Escribe `describir_computo()` que devuelva un diccionario con: `en_databricks`, `version_spark`,
`spark_connect` (True si `spark.sparkContext` falla) y `particiones_shuffle` (con `leer_conf`).
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

En serverless (Spark Connect) acceder a `spark.sparkContext` lanza una excepción: la capturamos para detectar el tipo
de cómputo. `leer_conf` evita que el notebook falle si la configuración no está expuesta.
</details>""")
nb.code('''
def describir_computo():
    try:
        spark.sparkContext
        conecta = False
    except Exception:
        conecta = True
    return {"en_databricks": EN_DATABRICKS, "version_spark": spark.version, "spark_connect": conecta,
            "particiones_shuffle": leer_conf("spark.sql.shuffle.partitions")}


print(describir_computo())
''')
nb.md("""
### 🟡 Ejercicio 2 (medio) · ¿Cuánto cuesta dejarlo encendido?

Un equipo usa un cluster all-purpose de 8 DBU/h de 8:00 a 18:00 (10 h), 22 días al mes, pero solo lo usa 4 h al día.
Con las tarifas ficticias, calcula el costo mensual en DBU: (a) sin auto-terminación, (b) con auto-terminación
(solo las 4 h de uso más 30 min de espera al día) y (c) moviendo esas 4 h a *jobs compute*.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El costo es lineal en las horas: `DBU/h × horas × días × tarifa`. La auto-terminación elimina las horas ociosas y
*jobs compute* además baja la tarifa por DBU. Las dos palancas se combinan.
</details>""")
nb.code('''
a = costo_mensual(8, 10, "all_purpose", dias=22)
b = costo_mensual(8, 4.5, "all_purpose", dias=22)
c = costo_mensual(8, 4, "jobs", dias=22)
print(f"(a) sin auto-terminación: {a} USD | (b) con auto-terminación: {b} USD | (c) jobs compute: {c} USD")
print(f"Ahorro total: {round(100 * (1 - c / a))} %")
''')
nb.md("""
### 🔴 Ejercicio 3 (difícil) · Revisor de configuraciones

Escribe `revisar_cluster(spec)` que devuelva una lista de advertencias para una definición de cluster all-purpose:

* sin `autotermination_minutes` o con 0 → `"sin auto-terminación"`;
* tamaño fijo (`num_workers`) en lugar de `autoscale` → `"sin autoescalado"`;
* `spark_version` que contenga `"ml"` → `"runtime ML: ¿lo necesitas?"`;
* `spark_conf` con `spark.executor.memory` → `"configuración de memoria fijada a mano"`.

Pruébala con `cluster_interactivo` y con una definición "mala".
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

Cada regla es una comprobación independiente sobre el diccionario. Usamos `.get()` con valores por defecto para no
fallar cuando falta una clave. Este tipo de revisión es lo que hacen las **políticas de cómputo**, pero antes de crear
el cluster.
</details>""")
nb.code('''
def revisar_cluster(spec):
    avisos = []
    if not spec.get("autotermination_minutes"):
        avisos.append("sin auto-terminación")
    if "autoscale" not in spec:
        avisos.append("sin autoescalado")
    if "ml" in spec.get("spark_version", "").lower():
        avisos.append("runtime ML: ¿lo necesitas?")
    if "spark.executor.memory" in spec.get("spark_conf", {}):
        avisos.append("configuración de memoria fijada a mano")
    return avisos


malo = {"spark_version": "17.3.x-cpu-ml-scala2.13", "num_workers": 20, "autotermination_minutes": 0,
        "spark_conf": {"spark.executor.memory": "30g"}}
print("interactivo:", revisar_cluster(cluster_interactivo))
print("malo       :", revisar_cluster(malo))
''')
nb.md("""
### 🟣 Ejercicio 4 (súper difícil) · Recomendador de cómputo

Escribe `recomendar_computo(carga)` que reciba un diccionario con las claves `tipo` (`"interactivo"`, `"job"`,
`"pipeline"`, `"bi"`), `necesita_rdd_o_r` (bool) y `puede_esperar` (bool), y devuelva uno de:
`"cluster dedicated"`, `"serverless notebooks"`, `"serverless jobs standard"`,
`"serverless jobs performance"`, `"serverless pipelines"`, `"sql warehouse serverless"`.
""")
nb.code("# ✍️ Tu solución aquí\n\n")
nb.md("""<details><summary><b>👀 Ver solución explicada</b></summary>

El orden de las reglas importa: primero lo que **obliga** a usar cómputo clásico (RDD o R no funcionan en serverless
ni en modo *standard*), luego el tipo de carga y, para Jobs, si tolera el arranque lento del modo Standard, que es
más barato.
</details>""")
nb.code('''
def recomendar_computo(carga):
    if carga.get("necesita_rdd_o_r"):
        return "cluster dedicated"
    tipo = carga["tipo"]
    if tipo == "bi":
        return "sql warehouse serverless"
    if tipo == "pipeline":
        return "serverless pipelines"
    if tipo == "job":
        return "serverless jobs standard" if carga.get("puede_esperar") else "serverless jobs performance"
    return "serverless notebooks"


casos = [{"tipo": "interactivo"}, {"tipo": "job", "puede_esperar": True}, {"tipo": "job"},
         {"tipo": "bi"}, {"tipo": "job", "necesita_rdd_o_r": True}, {"tipo": "pipeline"}]
for c in casos:
    print(f"{str(c):55} → {recomendar_computo(c)}")
''')

nb.md("""
## 12. Resumen

* **Serverless** (notebooks, jobs, pipelines, SQL): sin administración, arranque en segundos, pago por uso; Spark
  Connect (sin RDD ni `sparkContext`), sin Spark UI clásica, streaming solo `availableNow`.
* **Clásico**: *all-purpose* (interactivo, más caro) y *jobs compute* (para Jobs, más barato).
* Opciones: runtime **LTS**, modo de acceso **standard**/**dedicated**, autoescalado, auto-terminación, Photon, spot.
* **SQL warehouses**: serverless, pro, classic; tamaño = latencia, clusters = concurrencia.
* **Pools** = arranque rápido; **políticas** = límites y etiquetas. **DBU** = unidad de facturación.

**Siguiente:** `B02_guia_teorica.pdf` → `B02_ejercicios.ipynb` → `B02_evaluacion.pdf`.
""")

nb.guardar(DESTINO)
