# ExamRAG — Una aplicación de IA con RAG + evaluación, nacida de la revisión de curso

[![tests](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml/badge.svg)](https://github.com/huiren789/exam-rag/actions/workflows/tests.yml)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
![MIT](https://img.shields.io/badge/license-MIT-green)
[![Live demo](https://img.shields.io/badge/demo-live-green)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R)

<div align="center">

<img src="assets/demo.png" alt="ExamRAG demo: preguntar, recuperar, citar" width="880">

**RAG + sistema de evaluación: una estructura reutilizable y portable**

Empezó como una herramienta de repaso: búsqueda local, citas a nivel de frase y negativa explícita cuando el material no cubre la pregunta. Una **evaluación de 24 casos en cuatro dimensiones** (acierto / negativa / trazabilidad / generación de preguntas) fija el comportamiento a datos reproducibles. La misma estructura se puede migrar a tres escenarios profesionales: **preguntas sobre base de conocimiento / evaluación de Agent / análisis de bad cases** — cada uno etiquetado como capacidad actual / forma de migrar / trabajo futuro, sin exagerar.

[Demo interactivo Studio (estático)](https://huiren789.github.io/exam-rag/studio/) · [Demo en vivo (sin API key)](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) ·
[**Guía de migración (tres escenarios)**](MIGRATION.md) ·
[El problema](#el-problema) ·
[Portabilidad](#portabilidad-una-estructura-tres-escenarios) ·
[Usa tu curso en 30 segundos](#usa-tu-curso-en-30-segundos)

</div>

**Idioma**：[中文](README.md) · [English](README_en.md) · [日本語](README_ja.md) · [한국어](README_ko.md) · **Español**

> El curso de *Medición Educativa* incluido es un ejemplo. Cambia `data/material.txt` y el mismo proceso sirve para cualquier asignatura. El núcleo de búsqueda solo necesita la biblioteca estándar de Python. **Datos honestos:** **107 pruebas offline**, **evaluación de 24 casos en cuatro dimensiones + 6 comprobaciones con clave real**, último release **v0.8.0**. La evaluación es **de capa de recuperación y muestra pequeña**: ni una plataforma de evaluación de Agent ni una estimación de tasa de acierto.

## El problema

Si preguntas directamente a un modelo, la respuesta suena bien pero no sabes de dónde sale. Si lees el libro, acabas buscando el párrafo que necesitas en lugar de estudiando.

ExamRAG hace en tu máquina la parte de «encontrar el material». La búsqueda es offline y sus resultados se ven en pantalla; solo los bloques elegidos se envían al modelo. El prompt le exige usar únicamente esos bloques, citar la fuente al final y responder «no mencionado en el material» cuando la respuesta no esté ahí.

## Portabilidad: una estructura, tres escenarios

| Escenario | Capacidad actual (verificable aquí) | Forma de migrar (sigue [MIGRATION.md](MIGRATION.md); no es una función terminada) | Trabajo futuro (sin implementar — no lo presentes como hecho) |
| --- | --- | --- | --- |
| **Preguntas sobre base de conocimiento** | Tres recuperadores tras un único contrato `retrieve_fn`; evidencia por frase; negativa explícita; `data/material.txt` totalmente reemplazable | Cambia el corpus y el esquema de etiquetas, reutiliza `service.prepare_question` y la cadena de evidencia; umbrales en `examrag/config.py` | Contexto multiturno, aislamiento por permisos / inquilino, indexación incremental |
| **Evaluación de Agent** | Evaluación de 24 casos en cuatro dimensiones `examples/eval_cases.json`; punto de inyección `ask_fn` en `evalgen.run_extended` con stub determinista; registros por caso | Reformula `question → expected` como «tarea → comportamiento esperado», inyecta tu propio callable de Agent y reutiliza las cuatro dimensiones y el formato de log | Evaluación de trayectorias de Agent multipaso / llamadas a herramientas: **no existe**; aquí se evalúa la cadena recuperar → negar → citar |
| **Análisis de bad cases** | `examples/eval_run_offline.txt` / `eval_run_real.txt` registran rango, puntuación, decisión de negativa y frases de evidencia; los casos fallidos se conservan | Triaje manual en cuatro capas desde el log: rango / baja puntuación→recuperación; `refused` vs `should_refuse` distintos→decisión; evidencia ausente→trazabilidad; solo mala respuesta→generación | Analizador automático / panel: **no hay herramienta dedicada**; solo lectura manual del log |

## Usa tu curso en 30 segundos

El material incluido es solo un ejemplo. Tus apuntes deben ser texto plano con las etiquetas que reconoce el analizador. Deja los nombres de las etiquetas en chino:

```text
【掌握·Nombre del concepto】Texto del concepto, una idea por párrafo.
【理解·Otro concepto】...
【了解·Tercer concepto】...
```

Las tres etiquetas — 掌握 / 理解 / 了解 (dominado / comprendido / conocido) — determinan cuánto pesa cada bloque al generar preguntas. Después:

```bash
python -m examrag -q "tu pregunta" --material my.txt
```

O configura `EXAMRAG_MATERIAL=my.txt` una sola vez para no repetir el parámetro. Cambia el archivo y todo lo demás sigue funcionando: búsqueda, citas, generación ponderada de preguntas e interfaz web. La herramienta no está atada a un solo curso. Los detalles están en [Formato del material](#formato-del-material).

## Funciones

- **Búsqueda léxica local**: frecuencia de bigramas, refuerzo de títulos y menor peso para índices y resúmenes. Solo biblioteca estándar.
- **Búsqueda TF-IDF**: `--semantic`, también offline y sin dependencias.
- **Búsqueda vectorial**: `--vector`, con embeddings en caché. La primera vez requiere `pip install -e ".[vector]"` y descargar un modelo.
- **Evidencia por frase**: los resultados muestran las frases de origen que coincidieron y su solapamiento léxico. En la interfaz web, al hacer clic en una cita o en una línea de evidencia, el bloque correspondiente se resalta entre los resultados.
- **Generación ponderada de preguntas**: 掌握 ×3 / 理解 ×2 / 了解 ×1.
- **Reescritura de consultas, resumen de puntos clave y división de conceptos paralelos**: todo pasa por un único contrato `retrieve_fn`, así que funciona en los tres modos de búsqueda.
- **Modo `--dry-run` sin conexión**: muestra los resultados y el prompt armado sin red ni clave. Con `--vector` usa un stub determinista y no carga ningún modelo.
- **Interfaz web y FastAPI**: tres pestañas (preguntar / generar preguntas / solo buscar) y cinco endpoints documentados con Swagger; autenticación por token (Bearer / X-API-Key) y límite por IP al exponerlo.
- **Importación de material**: `--import` acepta PDF / Word / TXT y produce un borrador que requiere revisión manual de etiquetas (dependencia opcional).
- **107 pruebas offline**, CI en Python 3.8 / 3.11 / 3.13 y análisis estático con ruff.

## Inicio rápido

```bash
git clone https://github.com/huiren789/exam-rag.git
cd exam-rag
python -m examrag -q "¿Qué es la dificultad?" --dry-run   # offline, sin clave
python -m examrag                                          # modo interactivo
```

Para llamar a un modelo real, copia `.env.example` a `.env` y pon `SILICONFLOW_API_KEY`. Cualquier endpoint compatible con OpenAI se configura con `EXAMRAG_BASE_URL`. La [demo en vivo](https://examrag-demo.app.workbuddy.host/?sharecode=YTW7YFIS3R) genera las respuestas con WorkBuddy Cloud, así que no pide clave; la búsqueda y las citas siguen viniendo del backend local.

## Evaluación

`examples/eval_cases.json` contiene una **evaluación de 24 casos en cuatro dimensiones**: 10 acierto, 6 negativa, 4 trazabilidad, 4 generación de preguntas, con bloques esperados, indicadores de negativa y palabras clave de evidencia.

```bash
python -m examrag.evaluate --mode lexical --extended --ask offline --json
```

Las cuatro dimensiones son: **acierto** (se recuperó el bloque esperado), **negativa** (rechazó correctamente preguntas fuera del material), **trazabilidad** (la frase de evidencia apunta al original) y **generación** (las preguntas salen de bloques 掌握). Hay una comprobación aparte de 6 casos con clave real en `examples/eval_cases_real6.json`; los registros por caso están en `examples/eval_run_offline.txt` y `examples/eval_run_real.txt`.

El conjunto antiguo de 9 preguntas es solo una **línea base histórica** (no la métrica actual):

| Modo | hit@1 | hit@3 | MRR |
| --- | --- | --- | --- |
| Léxico (por defecto) | 0.778 | 0.889 | 0.815 |
| TF-IDF | 0.556 | 1.000 | 0.741 |

Son métricas de regresión sobre muestras pequeñas creadas a mano. No indican con qué frecuencia acierta el programa en un repaso real y no son estimaciones de tasa de éxito. Es **evaluación de capa de recuperación, no evaluación de Agent**; consulta [MIGRATION.md](MIGRATION.md) para ver el límite honesto de cada escenario.

## Formato del material

Escribe una idea por párrafo y marca cada bloque con 掌握 / 理解 / 了解. El material de *Medición Educativa* incluido tiene **112 bloques etiquetados y 6 líneas de encabezado**, de los capítulos 1, 2, 4, 5, 6 y 7, además de resúmenes y ejercicios de fin de capítulo. El texto original no tiene bloques de cuerpo para el capítulo 3; esa laguna se indica tal cual, sin rellenarla artificialmente.

## Limitaciones

- La búsqueda por defecto compara palabras. TF-IDF ayuda con otras redacciones; para sinónimos hace falta embeddings.
- Las frases de evidencia se cortan usando la puntuación china. En frases muy largas o afirmaciones que abarcan varias oraciones, la localización puede ser imprecisa.
- No hay contexto de conversación: cada pregunta se recupera por separado. Tampoco hay aislamiento por permisos / inquilino ni indexación incremental.
- La importación de PDF / Word / TXT solo genera un borrador; las etiquetas deben revisarse a mano.
- La HTTP API escucha en 127.0.0.1 por defecto; antes de exponerla hay autenticación por token y límite de peticiones por IP.
- Las llamadas con clave real se verificaron el 2026-11-29; consulta `examples/real_run.txt`.
- **La evaluación es de capa de recuperación.** No existen todavía la evaluación de trayectorias de Agent / llamadas a herramientas ni una herramienta automática de análisis de bad cases.
- No pongas claves en los archivos de material. Un material que no sea de confianza puede contener inyección de prompt.

## Documentación

[Guía de migración](MIGRATION.md) · [Documento completo en 中文](README.md) · [English](README_en.md) · [日本語](README_ja.md) · [한국어](README_ko.md) · [Decisiones de arquitectura](docs/adr) · [Contribuir](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## Licencia

[MIT](LICENSE) © 2026 huiren789
