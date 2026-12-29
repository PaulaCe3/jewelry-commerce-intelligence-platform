# Jewelry Commerce Intelligence Platform

**Proyecto 01 del portfolio profesional de PLATHEL.** Caso de consultoría de datos para **Aurelia Jewelry**, una empresa ficticia de joyería.

## Estado vigente — 29/12/2026

Aurelia Jewelry se completó como **demostración sintética de consultoría** de PLATHEL. La información no representa la actividad de una empresa real ni avala un despliegue comercial.

| Etapa | Dictamen y evidencia |
|---|---|
| Data Engineering v1 y ajustes v2 | **Aceptados:** contratos, arquitectura dimensional con hechos separados, reglas de calidad, conciliación y cargas reproducibles. [Aceptación](docs/DE_ACCEPTANCE.md) · [Warehouse v2](docs/AURELIA_DW_V2.md) · [Orquestación](docs/AURELIA_PIPELINE.md). |
| Data Analytics | **EDA aceptado:** indicadores y composición de pedidos y productos, con límites explícitos. [Aceptación](docs/EDA_ACCEPTANCE.md) · [Método](docs/AURELIA_EDA.md). |
| Business Intelligence | **V16 aprobado en Power BI Desktop local:** nueve tablas, ocho relaciones, 28/28 contrastes DAX, guardado, reapertura y actualización con privacidad activa. [Cierre V16](docs/BI_V16_CLOSURE.md) · [Modelo semántico](docs/BI_SEMANTIC_MODEL.md). No se validaron Service, gateway ni actualización programada. |
| Data Science v2 | **Estudio sintético cerrado:** el pronóstico redujo el error medio en 25,5 % y 31,1 % en las dos evaluaciones base. Los perfiles no cumplieron la estabilidad temporal y el modelo de cancelación no demostró utilidad operativa a costo 4:1. [Protocolo](docs/AURELIA_DS_V2_PROTOCOL.md) · [Métodos y resultados](docs/AURELIA_DS_V2.md). No hay modelos desplegados ni validación empresarial real. |

El caso integra tres niveles: datos confiables, información para decisiones y evaluación predictiva. La muestra operativa (30 pedidos; USD 920 capturados, USD 14 reembolsados y USD 906 de saldo neto capturado) y la simulación longitudinal de Data Science se mantienen separadas. Los importes son sintéticos, no ingresos contables ni beneficios. Se preserva la línea REES46 como investigación estructural independiente; sus límites semánticos no se resuelven con Aurelia.

## Entregables oficiales de consultoría

- [Informe de consultoría — Aurelia Jewelry (PDF, 17 páginas)](docs/portfolio/PLATHEL_Aurelia_Informe_Consultoria.pdf): alcance, resultados de ingeniería, análisis comercial, panel de gestión, evaluación predictiva, recomendaciones y anexo técnico.
- [Presentación ejecutiva — Aurelia Jewelry (PDF, 12 diapositivas)](docs/portfolio/PLATHEL_Aurelia_Presentacion_Resultados.pdf): síntesis de resultados y decisiones para una reunión con dirección.

Caso de portfolio con datos sintéticos propios de PLATHEL. La publicación de los dos PDF no incluye datos, bases, archivos de Power BI, editables ni recursos privados.

## Antecedentes de BI — registro histórico

Los estados siguientes describen entregas fechadas; los pendientes históricos de V14 y V16 no sustituyen el estado vigente indicado arriba.

**Cierre V16 — 22/12/2026:** actualización local de Power BI Desktop aprobada después de guardar, cerrar y reabrir. La solución usa una única frontera `Folder.Contents` para las seis fuentes binarias, sin desactivar privacidad. Metadatos correctos, 28/28 contrastes DAX y siete hashes de entradas coincidentes; reporte aprobado y entregables corporativos intactos. [Evidencia y alcance](docs/BI_V16_CLOSURE.md).

**Entregable Word (histórico) — 05/12/2026:** edición DOCX nativa editable y PDF correspondiente de 12 páginas, exportado por Word y revisado página por página. Conserva capturas reales y evidencia de la aceptación acotada; V16 continúa pendiente. [Archivos, reproducción y límites tipográficos](docs/BI_DELIVERABLE.md#edición-word-editable--2026-12-05). Documentos y recursos privados permanecen excluidos de Git.

**Aceptación Analytics & BI (histórico) — 05/12/2026:** EDA cerrado; dashboard editorial v3 aprobado estéticamente por la propietaria y aceptado para consulta del snapshot local. Nueve tablas, ocho relaciones y 28 contrastes DAX comprobados después de reabrir (incluyen los 16 históricos). V14 y navegación/restablecimiento comprobados. **V16 sigue parcial:** guardar/reabrir funciona; actualizar después de reabrir falla por privacidad de Power Query. No se declara cierre operativo integral. [Acta](docs/BI_ACCEPTANCE.md), [registro de validaciones](docs/BI_CLOSURE_VALIDATION.md) y [entregable corporativo de 12 páginas](docs/BI_DELIVERABLE.md). Datos, PDF, capturas y fuentes privadas excluidos de Git.

**BI editorial v3 (histórico) — 05/12/2026:** copias española e inglesa independientes, etiquetas comerciales sin códigos visibles, Space Grotesk y Switzer verificadas en renderizado nativo, barras horizontales y restablecimiento comprobado. 28/28 contrastes DAX por edición (16 históricos + 12 de etiquetas/cobertura), nueve pruebas editoriales y 13 de regresión del dashboard. Relaciones, claves y cálculos financieros preservados; cinco columnas de presentación y tres guardas técnicas ampliadas. No se declara cerrado BI: V16 sigue parcial por privacidad y la interfaz nativa depende del idioma de Desktop. [Ejecución, evidencias y límites](docs/BI_EDITORIAL_V3.md).

**Sistema cromático BI (histórico) — 04/12/2026:** Fjord Blue `#3E5862` para navegación activa e información financiera, musgo `#657B56` para completados y acentos orgánicos (excepción visual histórica de BI; no generalizable a nuevos entregables), con Mineral / Mar predominante. Variante local independiente `Aurelia_dashboard_PLATHEL_v2_fjord`, tema reutilizable actualizado y 13 pruebas aprobadas. Modelo intacto; V16 continúa parcial por privacidad de Power Query. [Aplicación, contraste y verificaciones](docs/BI_DASHBOARD_PLATHEL.md).

**Avance BI (histórico) — 03/12/2026:** dashboard PLATHEL v2 de tres páginas en copia local independiente, tema Mineral / Mar reutilizable y generador reproducible. Nueve pruebas nuevas y 16 contrastes DAX aprobados; navegación y restablecimiento comprobados en Desktop. V14 confirmada por la propietaria. V16 parcial: guardado/reapertura comprobados, actualización de Desktop bloqueada por privacidad de Power Query. No se declara aceptación BI final. Data Engineering v1 y EDA v1 conservan su cierre aceptado. [Diseño, ejecución, evidencias y limitaciones](docs/BI_DASHBOARD_PLATHEL.md).

## Línea REES46 — estado del proyecto

| Fase | Estado y alcance |
|---|---|
| Auditoría técnica | Archivo local recorrido completamente; calidad, estructura y procedencia documentadas |
| Normalización estructural v1 | **Aprobada**, con evidencia histórica de 39 pruebas y reproducibilidad byte a byte |
| Evidencia técnica SQLite | Capa local consultable, independiente de v1; pruebas y ejecución en EVIDENCE_SQLITE.md |
| Diccionario y validación semántica | Documentación preliminar disponible; **validación abierta** |
| Modelado analítico | **GO CON CONDICIONES** para revisión conceptual; sin implementación definitiva |
| KPIs comerciales definitivos | **NO GO** hasta resolver los bloqueos pertinentes |

La normalización conserva 95.911 registros: 90.559 filas de 13 campos y 5.352 de 11, incluidas las 2.589 repeticiones excedentes. Las filas cortas permanecen pendientes, sin alineación forzada. Estos números son resultados técnicos de auditoría, no ventas, pedidos ni clientes confirmados.

## Línea independiente: Aurelia Jewelry sintética

Aurelia Jewelry es ficticia. Se implementó una primera entrega vertical con datos sintéticos originales de PLATHEL: contratos de pedidos/artículos/pagos, generador determinista, staging transaccional con rechazos, integración y hechos dimensionales separados. Los importes USD son simulados; no son ventas observadas ni ingresos contables. No se copian datos ni distribuciones de REES46 u Olist. Olist queda descartado por ahora como fuente del portfolio comercial.

Código: src/aurelia; artefactos locales excluidos: data/aurelia. REES46, sus contratos y su evidencia SQLite permanecen independientes. Data Engineering v1 de Aurelia conserva su cierre aceptado dentro del alcance documentado; la validación semántica REES46 no se cierra por disponer de una simulación.

```powershell
python -B tests/run_aurelia_suite.py
```

Ejecución completa, contratos, límites y conciliación en [AURELIA_DW.md](docs/AURELIA_DW.md).

La versión aditiva v2 incorpora devoluciones físicas y reembolsos financieros separados, límites acumulados y saldos exclusivamente sintéticos, sin modificar v1 ni migrar sus bases. Contratos, comandos y pruebas en [AURELIA_DW_V2.md](docs/AURELIA_DW_V2.md). Se ejecuta con `python -B -m src.aurelia.v2`; pruebas con `python -B tests/run_aurelia_v2_suite.py`.

## Capacidades demostradas en REES46

- Auditoría reproducible de estructura, vacíos, duplicados, fechas y relaciones entre identificadores candidatos.
- Lectura secuencial con biblioteca estándar de Python, conservación del texto y trazabilidad por hash y línea de origen.
- Separación explícita entre hechos confirmados, inferencias y significados no verificados.
- Pruebas de CLI, integridad, reproducibilidad, manipulación de datos/metadatos y fallos de escritura controlados.
- Verificación independiente de registros y reportes, más medición documentada de tiempo y memoria.
- Diccionario preliminar, matriz de viabilidad y modelo conceptual sin anticipar conclusiones comerciales.

## Ejecución REES46 sin dataset

Requisito: Python 3.11 o superior. Esta fase usa exclusivamente biblioteca estándar; no requiere instalar dependencias, un entorno virtual ni el paquete del proyecto.

Si el intérprete se invoca como `python3`, `py` o mediante otra ruta en tu sistema, sustituí `python` en los comandos por ese ejecutable. No se necesitan rutas personales ni configuración específica del entorno de auditoría.

Desde la raíz del repositorio:

```powershell
python --version
python -B tests/run_suite.py --unit-only
```

La selección contiene **29 pruebas unitarias** con fixtures mínimos generados en directorios temporales y eliminados al finalizar. No necesita descargar datos ni crear archivos en data/raw o data/processed. El mensaje `UNIT ONLY - NO FULL APPROVAL` distingue esta verificación pública de la aceptación integral.

Las **39 pruebas completas**, incluidas las integraciones reales, se ejecutaron en el entorno de auditoría con datos locales y baseline oficial. Esos archivos no se distribuyen; la suite completa falla si faltan. No se debe prometer que un clon público sin datos ejecutará la integración ni descargar automáticamente el dataset para conseguirlo. Requisitos y comandos de integración en [PIPELINE.md](docs/PIPELINE.md).

## Estructura

```text
jewelry-commerce-intelligence-platform/
├── README.md
├── AGENTS.md
├── COPYRIGHT.md
├── .gitignore
├── pyproject.toml
├── src/       # Normalización estructural aprobada
├── tests/     # Unitarias, CLI, integración y verificador independiente
├── tools/     # Medición reproducible de recursos
├── docs/      # Auditoría, procedencia, diccionario, decisiones y estado
└── data/
    ├── raw/       # Solo .gitkeep en la versión pública
    └── processed/ # Solo .gitkeep en la versión pública
```

## Documentación y evidencias

- [Estado y verificaciones](docs/STATUS.md).
- [Auditoría técnica](docs/DATA_AUDIT.md).
- [Procedencia y condiciones de uso](docs/DATA_SOURCES.md).
- [Pipeline, contrato y pruebas](docs/PIPELINE.md).
- [Capa técnica SQLite: ejecución, consultas y pruebas](docs/EVIDENCE_SQLITE.md).
- [Diccionario preliminar de 13 posiciones](docs/DATA_DICTIONARY.md).
- [Validación semántica y cuestiones pendientes](docs/SEMANTIC_VALIDATION.md).
- [Viabilidad de indicadores y modelo conceptual](docs/ANALYTICS_FEASIBILITY.md).
- [Escenarios y criterios de desbloqueo](docs/SEMANTIC_SCENARIOS.md).
- [Decisiones y límites autorizados](docs/DECISIONS.md).

Las mediciones y resultados completos corresponden a ejecuciones documentadas sobre el archivo auditado, no a garantías universales de rendimiento ni a una nueva ejecución automática en GitHub.

## Fuente y límites de uso

La fuente analizada es REES46 Jewelry Store Purchase History. Referencias primarias: [catálogo de datos REES46](https://data.rees46.com/), [datasets REES46](https://rees46.com/en/datasets) y [ficha Kaggle identificada](https://www.kaggle.com/datasets/mkechinov/ecommerce-purchase-history-from-jewelry-store). El vínculo de edición y sus límites se explican en DATA_SOURCES.md; se verificaron la etiqueta de derechos y las condiciones publicadas de uso gratuito y atribución; el alcance de redistribución y usos comerciales adicionales continúa sin resolver.

**Este repositorio no distribuye datasets, registros individuales, muestras de clientes ni datos procesados de REES46.** Los informes conservan esquema, metodología y resultados agregados de calidad. Aurelia Jewelry es ficticia y no posee los datos; no se afirma relación comercial con la tienda original, REES46 o Kaggle.

## Limitaciones actuales de REES46 y próximos pasos

Siguen pendientes el encabezado oficial de la edición, la unidad física y clave de línea comercial, el papel de ciertos códigos, la moneda, precio unitario frente a importe, persistencia de identidad y causa de las repeticiones. La fuente declara un producto comprado por fila y agrupación por order_id; no confirma sus posiciones locales, cantidad ni pago. La aprobación del pipeline es estructural y no resuelve esos puntos.

La capa SQLite REES46 incluye únicamente SQL técnico de evidencia; no hay modelo comercial REES46. Aurelia incorpora Warehouse, dashboard y experimentos de Machine Learning exclusivamente sintéticos, con los dictámenes indicados en el estado vigente. No hay API ni despliegue de modelos en producción. En REES46 sigue pendiente obtener evidencia primaria para resolver las preguntas semánticas; no convertir hipótesis en KPIs de ventas, clientes, rentabilidad o RFM.

## Derechos y portfolio

Código y materiales originales de **PLATHEL**, con derechos reservados, **sin licencia open source**. Véase [COPYRIGHT.md](COPYRIGHT.md). El aviso no atribuye derechos sobre REES46 ni sobre materiales de terceros.

Repositorio de portfolio: [PaulaCe3/jewelry-commerce-intelligence-platform](https://github.com/PaulaCe3/jewelry-commerce-intelligence-platform).

## Orquestación y consumo sintético

Interfaz local sobre Aurelia v2: generación, carga, conciliación, aceptación independiente y seis vistas/CSV con grano explícito. [Comandos, contratos y límites](docs/AURELIA_PIPELINE.md).

```powershell
python -B -m src.aurelia.pipeline run --output data/aurelia/runs/seed42-orders30 --seed 42 --orders 30
python -B -m src.aurelia.pipeline verify --output data/aurelia/runs/seed42-orders30
python -B tests/run_aurelia_pipeline_suite.py
```

Sin datasets privados ni dependencias adicionales. Repetición idéntica: unchanged; otro contenido exige destino nuevo. Artefactos excluidos de Git. Data Engineering v1 conserva su [cierre aceptado](docs/DE_ACCEPTANCE.md); el consumo Power BI posterior tiene su propia aceptación y límites.

## Continuidad analítica — antecedente del 2026-12-02

EDA v1 cerrado y aceptado dentro del alcance sintético probado: [acta](docs/EDA_ACCEPTANCE.md). Preparado el [modelo semántico Power BI](docs/BI_SEMANTIC_MODEL.md), con diagrama, tablas, relaciones y matriz de filtros; [catálogo DAX](docs/BI_MEASURES.md), [validación](docs/BI_VALIDATION.md) y [guía Desktop](docs/BI_IMPLEMENTATION.md).

Modelo BI implementado y ejecutado en motor local mediante TOM/ADOMD: [evidencia de 16 contrastes DAX](docs/BI_RUNTIME_VALIDATION.md) y [automatización](docs/BI_AUTOMATION.md). En esa fecha, V14/V16 seguían parciales hasta interacción y guardar/reabrir Desktop; aún no existían el dashboard definitivo ni el estudio ML. Es un antecedente superado por el cierre vigente. El cierre DE v1 y el entregable corporativo aprobado permanecen intactos. La especificación BI se versiona para implementación y validación posteriores.

Dashboard BI v1 generado en copia privada para revisión: [diseño y evidencia](docs/BI_DASHBOARD.md). Tres páginas analíticas más QA; apertura y motor validados, presentación e interacción pendientes de aceptación.
