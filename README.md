# Kepler-Parsed-Requests

Resultados de aplicar el **Request Parser** de [Kepler](https://github.com/Mateo-Rubio/Kepler) a las solicitudes en lenguaje natural generadas con KEPLER Data Factory (KDF). El Request Parser es un modelo de lenguaje que lee una solicitud y la traduce a cuatro parámetros: día (`day`), franja horaria (`hour`), sensor (`sensor`) y prioridad (`priority`).

El repositorio contiene dos evaluaciones:

| Evaluación | Pregunta que responde | Referencia | Carpeta |
|---|---|---|---|
| **Muestra anotada** | ¿Quién lee mejor una solicitud: el validador de KDF o el Request Parser? | Lectura humana | `muestra/` |
| **Evaluación completa** | ¿Qué tan precisas son las solicitudes generadas, si las lee el Request Parser? | *Ground truth* de KDF | `maquina_a/` … `maquina_d/` |

Ambas están completas: la primera evalúa 390 solicitudes y la segunda las 612 000, en los dos casos con cinco modelos como parser.

## Contexto

KDF genera tareas de observación para constelaciones de satélites LEO y usa un modelo de lenguaje para redactar cada una como la solicitud de un operador. Luego valida que el texto exprese lo que pedía la tarea. Ese validador combina expresiones regulares (`day` y `hour`) y similitud de coseno entre *embeddings* (`sensor` y `priority`).

El validador puede equivocarse al leer. Por ejemplo, si el plazo está escrito con una paráfrasis, la expresión regular no lo encuentra y asigna `today` y `morning` por defecto. Por eso, el proyecto de grado *Optimización del Parseo Temporal, Validación Semántica y Evaluación de LLMs Decoder-Only en KEPLER-DF* evalúa una alternativa, **LLM-as-Parser**: reemplazar esa lectura por la de un modelo *decoder-only*, con la salida restringida a los mismos valores que usa KDF.

## Estructura del repositorio

```
Kepler-Parsed-Requests/
├── README.md
├── muestra/                                 Muestra anotada
│   ├── muestra.json                         Solicitudes sorteadas y etiquetas de cada extractor
│   ├── anotacion.csv                        Hoja de anotación, sin llenar
│   ├── anotacion_manual_limpio.csv          Lectura humana
│   ├── evaluacion_comun.py                  Funciones compartidas por los scripts
│   ├── evaluar_precision.py                 Precisión e intervalos de confianza
│   ├── evaluar_matrices_confusion.py        Matrices de confusión
│   ├── ejemplos_errores.py                  Ejemplos de desacuerdo con la lectura humana
│   ├── ejemplos_errores.csv
│   └── figuras/
└── maquina_a/ … maquina_d/                  Evaluación completa
    └── {modelo}/{estrategia}/temp_{T}/rep_{r}/scenario_{i}/
        └── parsed_requests_{parser}.json    Uno por cada modelo parser
```

Los nombres de los modelos usan `_` en lugar de `:` y `.` (por ejemplo, `phi3.5:3.8b` → `phi3_5_3_8b`).

`maquina_a/muestreo.json` y `maquina_a/muestreo_detalle.csv` provienen de un cálculo preliminar del tamaño de muestra. Ningún script actual los usa.

## Muestra anotada

Compara seis extractores con la lectura humana: el validador de KDF y el Request Parser con `gemma2:27b`, `llama3.1:8b`, `phi3.5:3.8b`, `phi4:14b` y `qwen2:7b`.

### Cómo se construyó

1. **Población:** 572 951 solicitudes. Son las 612 000 de las máquinas A a D, sin las de Chain-of-Thought que filtran su razonamiento en el texto.
2. **Sorteo:** 1 068 solicitudes al azar, sin reemplazo y con semilla 2026, que corresponden a 1 060 textos distintos.
3. **Lectura humana:** anotación a ciegas, viendo solo el texto, hasta reunir 385 textos con etiqueta en las cuatro categorías. Con ese tamaño, el margen de error al 95 % no supera 0,05. Los textos ambiguos en alguna categoría (`NA`) se descartaron.
4. **Unidades evaluadas:** 390, porque algunos de los 385 textos salieron sorteados más de una vez.

### Archivos

| Archivo | Contenido |
|---|---|
| `muestra.json` | Datos del sorteo (`seed`, `N`, `n`, `textos_distintos`) y una entrada en `filas` por cada solicitud sorteada. |
| `anotacion.csv` | Los 1 060 textos distintos en orden aleatorio, con las columnas `day`, `hour`, `sensor` y `priority` vacías. |
| `anotacion_manual_limpio.csv` | Los 385 textos con su lectura humana en esas cuatro columnas. |
| `ejemplos_errores.csv` | Dos textos por extractor y categoría en los que el extractor no coincide con la lectura humana. |

Cada entrada de `filas` en `muestra.json` contiene:

| Campo | Contenido |
|---|---|
| `maquina`, `modelo`, `estrategia`, `temp`, `rep`, `escenario`, `task_id` | Ubicación de la solicitud en KeplerDF-Datos |
| `texto` | Solicitud generada |
| `ground_truth` | Valores esperados según KDF |
| `kdf` | Etiquetas del validador de KDF, con su similitud y si acertó |
| `parsers` | Etiquetas asignadas por cada uno de los cinco modelos parser |
| `id_anotacion` | `id` del texto en los CSV de anotación |

### Resultados

Precisión frente a la lectura humana (n = 390), con el margen de error al 95 %:

| Extractor | Day | Hour | Sensor | Priority |
|---|---|---|---|---|
| **KDF** | 0,887 ± 0,031 | 0,972 ± 0,016 | 0,887 ± 0,031 | 0,877 ± 0,033 |
| `gemma2:27b` | 0,954 ± 0,021 | 0,972 ± 0,016 | 0,982 ± 0,013 | 0,982 ± 0,013 |
| `llama3.1:8b` | 0,956 ± 0,020 | 0,990 ± 0,010 † | 0,977 ± 0,015 | 0,977 ± 0,015 |
| `phi3.5:3.8b` | 0,954 ± 0,021 | 0,990 ± 0,010 † | 0,979 ± 0,014 | 0,972 ± 0,016 |
| `phi4:14b` | 0,954 ± 0,021 | 0,990 ± 0,010 † | 0,979 ± 0,014 | 0,977 ± 0,015 |
| `qwen2:7b` | 0,879 ± 0,032 | 0,990 ± 0,010 † | 0,982 ± 0,013 | 0,969 ± 0,017 |

† Menos de cinco errores: el margen es solo indicativo.

![Precisión de cada extractor frente a la lectura humana, con intervalos de confianza al 95 %](muestra/figuras/precision_intervalos.png)

- **Sensor y Priority:** los cinco modelos superan a KDF, que tiende a asignar `SAR` y prioridad media.
- **Day:** cuatro modelos superan a KDF. La excepción es `qwen2:7b`, que suele confundir `tomorrow` con `today`.
- **Hour:** no hay diferencias, porque la franja suele aparecer escrita de forma literal.

### Reproducir los resultados

Los scripts requieren Python 3.10 o superior y `matplotlib`. No necesitan Ollama ni los demás repositorios, porque solo leen los archivos de `muestra/`.

```bash
python -m pip install matplotlib
python muestra/evaluar_precision.py
python muestra/evaluar_matrices_confusion.py
python muestra/ejemplos_errores.py
```

| Script | Salida |
|---|---|
| `evaluar_precision.py` | Tabla por consola y `figuras/precision_intervalos.png` y `.pdf` |
| `evaluar_matrices_confusion.py` | Tablas por consola y `figuras/confusion_{categoria}.pdf`. En `day` y `hour`, el panel de KDF tiene una columna adicional para los textos sin etiqueta. |
| `ejemplos_errores.py` | `ejemplos_errores.csv`. Admite `--por-categoria`, `--semilla` y `--salida`. |

Los dos primeros admiten `--por-texto`, que cuenta cada texto una sola vez (n = 385).

## Evaluación completa

Contiene las etiquetas de los cinco modelos parser para las 612 000 solicitudes de KeplerDF-Datos:

| Factor | Niveles |
|---|---|
| Modelo que generó la solicitud (`{modelo}`) | `gemma2_27b`, `llama3_1_8b`, `phi3_5_3_8b`, `phi4_14b`, `qwen2_7b` |
| Estrategia de *prompting* | `zero_shot`, `few_shot`, `chaining`, `chain_of_thought` |
| Temperatura de generación | 0.0, 0.2, 0.4, 0.6, 0.8, 1.0 |
| Repeticiones | 10: dos en las máquinas A y C, tres en B y D |
| Escenarios | 34, de 15 tareas cada uno |
| Modelo que leyó la solicitud (`{parser}`) | Los mismos cinco, siempre a temperatura 0.0 |

En total son 204 000 archivos. La ruta de cada uno es la misma que la de su escenario en KeplerDF-Datos, donde está el texto de las solicitudes. La carpeta `maquina_{x}` indica dónde se **generó** la solicitud, no dónde se leyó.

### Formato de `parsed_requests_{parser}.json`

Una lista con las 15 tareas del escenario:

```json
{
  "task_id": "TASK_GEN_001",
  "parsed": {
    "day": "today",
    "hour": "overnight",
    "sensor": "VNIR",
    "priority": "low priority background survey filler task flexible schedule"
  },
  "parser_match": { "day_match": false, "hour_match": true, "sensor_match": true, "priority_match": true },
  "validation":   { "day_match": true,  "hour_match": true, "sensor_match": true, "priority_match": true }
}
```

| Campo | Contenido |
|---|---|
| `parsed` | Etiquetas asignadas por el modelo parser |
| `parser_match` | Si cada etiqueta del parser coincide con el *ground truth* |
| `validation` | Si cada etiqueta de KDF coincide con el *ground truth*, copiado de KeplerDF-Datos |

Valores posibles de `parsed`:

| Categoría | Valores |
|---|---|
| `day` | `today`, `tomorrow`, `the day after tomorrow`, `in three days`, `in four days` |
| `hour` | `morning`, `mid-day`, `afternoon`, `evening`, `overnight` |
| `sensor` | `VISUAL`, `SAR`, `TIR`, `VNIR`, `NIR` |
| `priority` | La descripción completa del nivel, que empieza por `low`, `medium` o `high` |

### Antes de analizar estos datos

- **`parser_match` no mide la calidad del parser.** Un `false` puede deberse a que la solicitud se generó mal o a que el parser la leyó mal. La calidad del parser se mide en `muestra/`, frente a la lectura humana.
- **Chain-of-Thought necesita un filtro.** Aquí se incluyen las solicitudes que filtran su razonamiento. Ese razonamiento copia los valores esperados, así que el parser puede acertar sobre un texto que no es una solicitud. En el proyecto, esos casos cuentan como fallo en todas las categorías. Para identificarlos hace falta el texto, que está en KeplerDF-Datos; la regla está en su script `analysis/generar_unificado.py`.

### Ejemplo de uso

Precisión en `day` de tres estrategias a temperatura 0.0, según `phi4:14b`, en una repetición de la máquina A. Se ejecuta desde la raíz del repositorio:

```python
import json
import pathlib

parser = "phi4_14b"
for estrategia in ("zero_shot", "few_shot", "chaining"):
    aciertos = total = 0
    patron = f"maquina_a/*/{estrategia}/temp_0.0/rep_1/*/parsed_requests_{parser}.json"
    for archivo in pathlib.Path(".").glob(patron):
        for tarea in json.loads(archivo.read_text(encoding="utf-8")):
            aciertos += tarea["parser_match"]["day_match"]
            total += 1
    print(f"{estrategia}: {aciertos / total:.3f} ({total} solicitudes)")
```

```
zero_shot: 0.921 (2550 solicitudes)
few_shot: 0.992 (2550 solicitudes)
chaining: 0.995 (2550 solicitudes)
```

### Cómo se generó

Con `evaluar_todo.py` y `auto_commit.py`, en la rama `request_parser_tests` de [Kepler](https://github.com/Mateo-Rubio/Kepler/tree/request_parser_tests), cuyo README explica cómo ejecutarlos. Los commits automáticos están firmados como `maquina_f`, el equipo que ejecutó el parser.

## Clonar solo una parte

El repositorio tiene más de 200 000 archivos. Para descargar solo la muestra anotada:

```bash
git clone --filter=blob:none --sparse https://github.com/Mateo-Rubio/Kepler-Parsed-Requests.git
cd Kepler-Parsed-Requests
git sparse-checkout set muestra
```

Para agregar los datos de una máquina: `git sparse-checkout add maquina_a`.
