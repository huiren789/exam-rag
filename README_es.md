# ExamRAG — Aplicación de IA con RAG + evaluación

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG demo: preguntar, recuperar, citar" width="880">

**Una estructura RAG reutilizable, respaldada por evaluación reproducible**

Búsqueda local, citas a nivel de frase y negativa explícita cuando el material no cubre la pregunta. Una **evaluación de 24 casos en cuatro dimensiones** (acierto / negativa / trazabilidad / generación de preguntas) fija el comportamiento a datos reproducibles. La misma estructura se puede migrar a **preguntas sobre base de conocimiento / evaluación de Agent / análisis de bad cases**.

[▶ Demo de decisión de Agent en 2 minutos](assets/demo-walkthrough.webm) — pregunta → decisión del Agent → llamada a herramienta → respuesta con citas.

[Demo interactivo Studio (estático)](https://huiren789.github.io/exam-rag/studio/) · [Demo en vivo (sin API key)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**Guía de migración (tres escenarios)**](MIGRATION.md) ·
[El problema](#el-problema) ·
[Usa tu curso en 30 segundos](#usa-tu-curso-en-30-segundos)

</div>

**Idioma**：[中文](README.md) · [English](README_en.md) · [日本語](README_ja.md) · [한국어](README_ko.md) · **Español**

> **Resumen de portabilidad**: la columna izquierda lista capacidades implementadas y verificables en este repositorio; la derecha, los pasos de la [guía de migración](MIGRATION.md). La evaluación cubre la cadena recuperar → negar → citar. La evaluación de trayectorias multipaso de Agent y la atribución automática de bad cases están en el [Roadmap](#roadmap).

| Escenario | Capacidad implementada (verificable aquí) | Vía de migración (ver [MIGRATION.md](MIGRATION.md)) |
| --- | --- | --- |
| **Preguntas sobre base de conocimiento** | Tres recuperadores tras un único contrato `retrieve_fn`; evidencia por frase; negativa explícita; `data/material.txt` totalmente reemplazable | Cambia el corpus y el esquema de etiquetas, reutiliza `service.prepare_question` y la cadena de evidencia; umbrales en `examrag/config.py` |
| **Evaluación de Agent** | Evaluación de 24 casos en cuatro dimensiones `examples/eval_cases.json`; punto de inyección `ask_fn` en `evalgen.run_extended` con stub determinista; registros por caso; enrutamiento de tres ramas en un paso (`retrieve` / `query` / `refuse`) | Reformula `question → expected` como «tarea → comportamiento esperado», inyecta tu propio callable de Agent y reutiliza las cuatro dimensiones y el formato de log |
| **Análisis de bad cases** | `examples/eval_run_offline.txt` / `eval_run_real.txt` registran rango, puntuación, decisión de negativa y frases de evidencia; los casos fallidos se conservan | Triaje en cuatro capas desde el log: rango / baja puntuación→recuperación; `refused` vs `should_refuse`→decisión; evidencia ausente→trazabilidad; calidad de la respuesta→generación |

> **Datos verificables**: el núcleo de búsqueda solo necesita la biblioteca estándar de Python (3.8+); **118 pruebas offline superadas**; **evaluación de 24 casos en cuatro dimensiones + 6 comprobaciones con clave real**; último release **v0.8.0**. El conjunto de evaluación, los registros por caso y las ejecuciones están todos en el repositorio; las métricas incluyen su tamaño de muestra y su alcance.

**Evidencia clave en 30 segundos**

- **Ver**: [demo de decisión de Agent en 2 minutos](assets/demo-walkthrough.webm) — grabación real del navegador: pregunta → elección de rama → traza de herramienta → respuesta con evidencia resaltada; dirigido por stubs offline y marcado como «demo data» en la página.
- **Probar**: [demo en vivo (sin clave)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) — pestañas preguntar / generar preguntas / solo buscar, con resaltado de evidencia.
- **Verificar**: [conjunto de 24 casos](examples/eval_cases.json) y [registro por caso](examples/eval_run_real.txt) — acierto, negativa, trazabilidad y generación, con léxico y TF-IDF comparados bajo el mismo protocolo.
- **Rastrear**: [registro de iteraciones](examples/iteration_log.md) — cada cambio tiene commit, descripción y métricas antes/después.
- **Revisar**: [entrada del portafolio](PORTFOLIO.md), [PRD](PRD.md) y [prototipo interactivo](https://examrag-prototype.app.workbuddy.host/?sharecode=RV44J2ZAG6).

> El texto de *Medición Educativa* incluido es para uso de estudio y no contiene páginas escaneadas del libro original.

## El problema

Si preguntas directamente a un modelo, la respuesta suena bien pero no sabes de dónde sale. Si lees el libro, acabas buscando el párrafo que necesitas en lugar de estudiando.

ExamRAG hace en tu máquina la parte de «encontrar el material». La búsqueda es offline y sus resultados se ven en pantalla; solo los bloques elegidos se envían al modelo. El prompt le exige usar únicamente esos bloques, citar la fuente al final y responder «no mencionado en el material» cuando la respuesta no esté ahí.

## Posicionamiento del proyecto

> **Versión**: el último release de GitHub es **v0.8.0** ([notas](https://github.com/huiren789/exam-rag/releases/tag/v0.8.0)), coherente con este README y el PRD: **118 pruebas / evaluación de 24 casos en cuatro dimensiones / v0.8.0**.
>
> **Adecuación a puestos**: la estructura de recuperación / citas / negativa y el método de evaluación se migran a **preguntas sobre base de conocimiento / evaluación de Agent / análisis de bad cases**; la receta de cada escenario está en [MIGRATION.md](MIGRATION.md).

- **Usuario y escenario**: el autor es estudiante de tecnología educativa; el corpus incluido se creó fotografiando un libro página a página. Cuatro compañeros dieron comentarios reales de uso. El usuario más constante (17 días) detectó un conflicto entre esta herramienta y un modelo generativo sobre un mismo punto de conocimiento, siguió la cita hasta el libro y confirmó el error del modelo, tras lo cual tomó el hábito de verificar. Otro usuario desarrolló sin instrucciones un flujo de «buscar pregunta → identificar tema → verificar → responder» y empezó a listar todos los puntos de conocimiento. El posicionamiento convergió en «una herramienta para verificar conocimientos inciertos». Detalles: [`examples/user_feedback.md`](examples/user_feedback.md).
- **Decisión de producto**: búsqueda local + evidencia por frase + negativa explícita, en lugar de «conectar un modelo y ya», porque el usuario necesita algo verificable, no una redacción más fluida.
- **Hábito de datos**: conjuntos de evaluación reproducibles en lugar de ajustes subjetivos; el alcance de los datos y la dependencia del modelo se indican abiertamente.

## Usa tu curso en 30 segundos

El material incluido es solo un ejemplo. Tus apuntes deben ser texto plano con las etiquetas que reconoce el analizador:

```text
【掌握·Nombre del concepto】Texto del concepto, una idea por párrafo.
【理解·Otro concepto】...
【了解·Tercer concepto】...
```

Las tres etiquetas — 掌握 / 理解 / 了解 (dominado / comprendido / conocido) — determinan cuánto pesa cada bloque al generar preguntas. Después:

```bash
python -m examrag -q "tu pregunta" --material my.txt
```

O configura `EXAMRAG_MATERIAL=my.txt` una sola vez. Cambia el archivo y todo lo demás sigue funcionando: búsqueda, citas, generación ponderada de preguntas e interfaz web. Los detalles están en [Formato del material](#formato-del-material).

Importación desde PDF / Word (dependencia opcional):

```bash
pip install -e ".[import]"
python -m examrag --import textbook.pdf
```

La importación produce un **borrador**: los bloques con etiqueta se conservan y los párrafos sin ella se marcan 【了解·待标注】. Las etiquetas determinan la ponderación de las preguntas, así que deben revisarse a mano según tus objetivos de aprendizaje antes de incorporarlas a `data/material.txt`. Los PDF escaneados requieren OCR previo.

## Funciones

- **Búsqueda léxica local**: frecuencia de bigramas, refuerzo de títulos y menor peso para índices y resúmenes. Solo biblioteca estándar.
- **Búsqueda TF-IDF**: `--semantic`, también offline y sin dependencias.
- **Búsqueda vectorial**: `--vector`, con embeddings en caché. La primera vez requiere `pip install -e ".[vector]"` y descargar un modelo.
- **Evidencia por frase**: los resultados muestran las frases de origen coincidentes y su solapamiento léxico; en la interfaz web, al hacer clic en una cita se resalta el bloque correspondiente.
- **Evaluación**: conjunto de 24 casos en cuatro dimensiones (acierto / negativa / trazabilidad / generación de preguntas).
- **Generación ponderada de preguntas**: los bloques 掌握 tienen el mayor peso y los 了解 el menor.
- **Reescritura de consultas, resumen de puntos clave y división de conceptos paralelos**: todo pasa por un único contrato `retrieve_fn`, así que funciona en los tres modos de búsqueda.
- **Modo `--dry-run` sin conexión**: muestra los resultados y el prompt armado sin red ni clave. Con `--vector` usa un stub determinista.
- **Interfaz web y FastAPI**: tres pestañas y seis endpoints con documentación Swagger; autenticación por token y límite por IP al exponerlo.
- **Importación de material**: `--import` acepta PDF / Word / TXT y produce un borrador que requiere revisión manual de etiquetas.
- **118 pruebas offline**, CI en Python 3.8 / 3.11 / 3.13 y análisis estático con ruff.

## Inicio rápido

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "¿Qué es la dificultad?" --dry-run   # offline, sin clave
python -m examrag                                          # modo interactivo
```

Para llamar a un modelo real, copia `.env.example` a `.env` y pon `SILICONFLOW_API_KEY`. Cualquier endpoint compatible con OpenAI se configura con `EXAMRAG_BASE_URL`. La [demo en vivo](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) genera las respuestas con WorkBuddy Cloud, así que no pide clave; la búsqueda y las citas siguen viniendo del backend local.

## Interfaz web y HTTP API

```bash
pip install -e ".[api]"
python -m examrag.web    # http://127.0.0.1:8000
python -m examrag.api    # http://127.0.0.1:8000/docs
```

| Método | Ruta | Uso |
| --- | --- | --- |
| GET | `/health` | Comprobación de estado (versión, bloques, si hay clave configurada) |
| POST | `/retrieve` | Solo búsqueda local |
| POST | `/prompt` | Prompt armado y resultado de búsqueda, sin llamar al modelo |
| POST | `/agent` | Decisión de un paso: `retrieve` / `query` / `refuse` con su traza |
| POST | `/ask` | Pregunta con búsqueda y respuesta citada |
| POST | `/exam` | Generación de preguntas ponderada por nivel de dominio |

**Antes de exponer la API**: la autenticación está desactivada por defecto. Configura `EXAMRAG_API_TOKEN` para exigir token (Bearer / X-API-Key) en los endpoints de negocio y `EXAMRAG_RATE_LIMIT=N` para limitar por IP. Las claves y los tokens se leen solo del entorno o `.env`, nunca de peticiones o respuestas HTTP. Ejemplos completos en `examples/api_examples.txt`.

## Evaluación

**Evaluación de cuatro dimensiones** (protocolo actual): `examples/eval_cases.json` contiene 24 casos — 10 acierto, 6 negativa, 4 trazabilidad, 4 generación de preguntas, anotados contra el libro únicamente.

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --log examples/eval_run_offline.txt
python -m examrag.evaluate --cases examples/eval_cases_real6.json --mode lexical --extended \
  --ask real --max-tokens 128 --log examples/eval_run_real.txt
```

`--ask offline` usa un stub determinista para evaluar la cadena recuperar → decisión de negativa → evidencia sin llamar al modelo; `--ask real` llama al modelo en cada caso. La evidencia de la capa de generación proviene de una comprobación de 6 casos con clave real que cubre las cuatro dimensiones. Métricas, tamaño de muestra, protocolo y salida raw por caso: [informe de evaluación](examples/eval_report.md), [registro offline](examples/eval_run_offline.txt), [registro con clave real](examples/eval_run_real.txt).

## Formato del material

Escribe una idea por párrafo y marca cada bloque con 掌握 / 理解 / 了解. El material incluido tiene **117 bloques: 111 etiquetados y 6 líneas de encabezado**, de los capítulos 1, 2, 4, 5, 6 y 7 además de resúmenes y ejercicios de fin de capítulo. El texto original no tiene bloques de cuerpo para el capítulo 3.

## Limitaciones

- La búsqueda por defecto compara palabras. TF-IDF ayuda con otras redacciones; para sinónimos hace falta embeddings.
- Las frases de evidencia se cortan usando la puntuación china. En frases muy largas o afirmaciones que abarcan varias oraciones, la localización puede ser imprecisa.
- No hay contexto de conversación: cada pregunta se recupera por separado. Tampoco hay aislamiento por permisos / inquilino ni indexación incremental.
- La importación de PDF / Word / TXT solo genera un borrador; las etiquetas deben revisarse a mano.
- La HTTP API escucha en 127.0.0.1 por defecto; antes de exponerla hay autenticación por token y límite de peticiones por IP.
- La evaluación es de capa de recuperación y sobre muestras pequeñas creadas a mano; las métricas sirven para comparar regresiones bajo el mismo protocolo, no como estimación de tasa de éxito.
- La calidad de la respuesta depende del modelo configurado. Las llamadas con clave real para preguntar / generar preguntas / resumir están registradas en `examples/real_run.txt`. El timeout por defecto es de 90 segundos; si el modelo es lento, usa `EXAMRAG_TIMEOUT=180` con `EXAMRAG_MAX_TOKENS=256`.
- No pongas claves en los archivos de material. Un material que no sea de confianza puede contener inyección de prompt.

## Roadmap

- [x] Búsqueda léxica, generación ponderada de preguntas, reescritura de consultas, dry-run offline
- [x] Pruebas unitarias, CI, evaluación de cuatro dimensiones, registros por caso
- [x] Interfaz web, búsqueda TF-IDF / embedding, FastAPI con seis endpoints
- [x] Enrutamiento de Agent de tres ramas en un paso con traza verificable
- [x] Importación de PDF / Word con borrador para revisión manual
- [ ] Evaluación de trayectorias de Agent multipaso / llamadas a herramientas
- [ ] Atribución automática de bad cases y panel
- [ ] Contexto multiturno, aislamiento por permisos / inquilino, indexación incremental

## Documentación

[Guía de migración](MIGRATION.md) · [Documento completo en 中文](README.md) · [English](README_en.md) · [日本語](README_ja.md) · [한국어](README_ko.md) · [Decisiones de arquitectura](docs/adr) · [Contribuir](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## Licencia

[MIT](LICENSE) © 2026 huiren789
