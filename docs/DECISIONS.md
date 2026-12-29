# Decisiones del proyecto

## 2026-12-29 — Publicación de entregables oficiales y cierre de Aurelia

Decisión: publicar únicamente los dos PDF finales de consultoría autorizados por la propietaria en `docs/portfolio/`, con enlaces desde README y registro del cierre. Mantener las copias internas, editables, datos, recursos y evidencias privadas fuera de Git.

Motivo: dejar un caso de portfolio consultable por dirección y futuros clientes, sin repetir etapas aceptadas ni presentar los resultados sintéticos como impacto comercial real. Alternativa descartada: incorporar toda la carpeta de entregables privados o modificar el pipeline y sus cálculos. Consecuencia: Aurelia queda cerrada como demostración sintética; la validación semántica REES46 y los requisitos de una implementación real no cambian.

## 2026-12-22 — Frontera única de origen para V16

- Decisión: mantener privacidad activa y resolver el firewall de Power Query mediante una sola fuente `Folder.Contents`, con seis binarios seleccionados por nombre detrás de `srcAurelia`.
- Motivo: seis consultas `File.Contents` independientes podían actualizar en memoria, pero volvían a bloquear siete consultas después de guardar y reabrir. Una frontera común conserva el aislamiento sin ignorar privacidad.
- Consecuencia: V16 Desktop local queda aprobado tras actualización, guardado, cierre, reapertura, segunda actualización, 28/28 contrastes DAX y hashes estables. Solo cambian expresiones M y orden de consultas en una copia privada; reporte, modelo de negocio y entregables quedan preservados. [Evidencia](BI_V16_CLOSURE.md).

## 2026-12-05 — Edición corporativa Word editable

- Decisión: producir un DOCX nativo y su PDF en una edición independiente, reutilizando el contenido revisado y las capturas del informe BI anterior. No reemplazar texto/tablas por imágenes de página ni modificar el dashboard.
- Motivo: la propietaria solicita Word como entregable editable. La aceptación técnica previa se mantiene acotada; no se repiten auditorías ni se declara V16 resuelta.
- Implementación: python-docx y recursos locales; apertura de solo lectura y exportación con Word 16.0. Space Grotesk conserva su nombre público con alias interno verificado del mismo archivo; Switzer se presenta mediante glifos rasterizados en el PDF nativo, con texto auxiliar invisible para búsqueda. No es sustitución visual por Calibri ni incrustación vectorial de Switzer. Se documenta la limitación.
- Consecuencias: 12 páginas revisadas; edición previa y archivos protegidos intactos. Commit/push autorizados para generador y documentación; DOCX, PDF, imágenes, fuentes y datos excluidos. [Guía](BI_DELIVERABLE.md#edición-word-editable--2026-12-05).

## 2026-12-05 — Aceptación acotada y entregable Analytics & BI

- Decisión: registrar aprobación estética de la propietaria para editorial v3, mantener EDA cerrado y aceptar BI solo para consulta/interacción del snapshot local comprobado. Se autoriza commit y push de documentación/generador, sin datos ni recursos privados.
- Motivo: 28 contrastes coinciden en sesión reabierta, con metadatos 9/8 y V14/interacción comprobados. El refresco tras reapertura falló por privacidad, aunque un intento anterior en la sesión previa completó. No es defendible declarar refresco reproducible ni cierre operativo integral.
- Alternativa descartada: cerrar V16 por los totales conservados o desactivar privacidad. Se preservan consultas, relaciones, diseño y medidas aprobadas.
- Consecuencia: informe corporativo de 12 páginas con capturas nativas y fuente HTML editable; DE/EDA y entregables previos intactos. V16 queda como siguiente corrección funcional concreta. [Acta](BI_ACCEPTANCE.md) y [validaciones](BI_CLOSURE_VALIDATION.md). ML no iniciado.

## 2026-12-05 — Refinamiento editorial bilingüe v3

Se implementan copias ES/EN separadas, sin sobrescribir Fjord ni versiones anteriores. Etiquetas calculadas unívocas conservan claves y relaciones; se amplían tres guardas técnicas para reconocer filtros sobre etiquetas, sin modificar los cálculos de las 21 medidas públicas. Se mantienen nueve tablas, ocho relaciones y 30 medidas. No se atribuyen pagos/reembolsos a productos. El marcador de catálogo desconocido se exige ausente mediante DAX.

Space Grotesk para títulos/cifras y Switzer para cuerpo, con Medium/Semibold donde corresponde. La propietaria autorizó instalar Space Grotesk desde recursos locales para su usuario; no se descargaron fuentes. Se rechazó la sustitución inicial por Times, se reiniciaron las sesiones y se verificaron las fuentes reales en PDF nativo, además del JSON. Se conserva el wordmark original y se retira Inter del sistema BI vigente, sin reescribir entregables históricos protegidos.

Navegación sin números, Product Intelligence en ambas copias, Postventa corto en ES, filtros más altos, reset Fjord opaco y barras de productos horizontales. Se conserva el formato monetario dinámico histórico. La copia inglesa traduce negocio y presentación, pero «Todas» y otros textos nativos dependen del idioma de Desktop; no se cambió la preferencia global. V16 sigue parcial. [Contratos, pruebas y limitaciones](BI_EDITORIAL_V3.md). Se autoriza publicación por instrucción expresa de la propietaria, excluyendo datos, PBIP, fuentes y recursos privados.

## 2026-12-04 — Fjord Blue y musgo autorizados para el dashboard

Se aplica la instrucción posterior de la propietaria: Fjord #3E5862 y musgo #657B56 complementan Mineral / Mar; el nuevo musgo sustituye #4F5948 en esta presentación sin cambiar el manual original. Azul para navegación, finanzas e institución; verde para completados/recibidos y acentos relevantes; Deep Rock para la jerarquía máxima. No se codifica toda la semántica solo por color: medidas, etiquetas y leyendas siguen explícitas.

Contraste sobre Foam: Fjord 6,56:1 y musgo 4,03:1; musgo limitado a cifras grandes y marcas, texto pequeño oscuro. La página activa se identifica mediante textbox nativo de fondo Fjord, conservando dos botones para los demás destinos; evita la atenuación observada del botón hacia su propia página. Copia independiente Fjord, modelo y fuentes intactos; 13 pruebas y 16 contrastes DAX aprobados, revisión visual de las tres páginas. No se declara resuelto V16 ni se repite su bloqueo de privacidad. Se publican únicamente código, tema, pruebas y documentación; no PBIP, recursos internos, cachés o datos. [Detalle](BI_DASHBOARD_PLATHEL.md).

## 2026-12-03 — Dashboard PLATHEL v2 en copia independiente

Se crea una extensión modular de presentación, sin modificar el generador histórico ni el modelo. Se utiliza el SVG original del wordmark extraído del manual local y la paleta oficial, incluido musgo #4F5948. Segoe UI sustituye únicamente las tipografías no instaladas en visuales nativos. Recursos oficiales, fuentes, PBIP, cachés y datos quedan fuera de Git; se publican generador, pruebas, tema y documentación.

Nombres de productos mediante leyenda de presentación conservando claves; no se añaden atributos semánticos. Ecuación financiera no aditiva, producto sin asignación de pagos/reembolsos, regiones física/financiera y filtros locales separados. Navegación y limpieza nativas probadas en Desktop.

Se mantienen separados nueve tests estructurales aprobados, 16 contrastes DAX coincidentes e inspección de las tres páginas. V14 se registra como confirmación de la propietaria. V16 permanece parcial: guardar/cerrar/reabrir funciona; refresco UI falla por Formula.Firewall en FactDevolucion. Se descarta desactivar privacidad o cambiar M para aparentar aprobación. Pendientes de diseño y limitaciones en [BI_DASHBOARD_PLATHEL.md](BI_DASHBOARD_PLATHEL.md). La propietaria autoriza publicar avances con su estado explícito; no se declara aceptación BI final ni se produce aún el informe ejecutivo.

## 2026-10-19 — Normalización estructural conservadora v1

Decisión: implementar el pipeline autorizado usando solo biblioteca estándar. Salida JSONL con valores originales como texto, nombres técnicos posicionales para anchura 13 y sin alineación para anchura 11. Preservar repeticiones y marcar incertidumbres. Clave técnica: hash del archivo y línea física.

Motivo: DATA_AUDIT.md no identifica inequívocamente los campos intermedios omitidos, ni confirma nombres semánticos o causas de repetición. El usuario autorizó explícitamente el pipeline y fixtures unitarios; esto amplía el alcance inicial de AGENTS.md.

Alternativas: insertar dos vacíos en posiciones supuestas; deduplicar por contenido o pedido-producto; asignar nombres comerciales a columnas. Descartadas porque modificarían interpretaciones o multiplicidades sin evidencia suficiente. Se eligió JSONL porque permite listas de anchura variable y conserva texto/errores sin fabricar un esquema uniforme.

Consecuencias: los 95.911 registros y 2.589 excedentes se conservan, pero no quedan habilitados como ventas validadas. Se requiere un destino nuevo por ejecución y hashes para reproducibilidad. El contrato de una línea física por registro se basa en la inspección exhaustiva del archivo; las anomalías futuras se conservan con marcas, no se reparan. Los datos y reportes con trazabilidad permanecen locales en data/processed, excluidos de Git.

Verificación: 13 pruebas aprobadas, incluida integración completa y reproducibilidad byte a byte; ejecución local con --check-audit satisfactoria. Detalle en STATUS.md y guía en PIPELINE.md.

## 2026-10-19 — Cierre de observaciones de QA de v1

Decisión: conservar exactamente el contrato y salidas de v1 para el archivo auditado, endureciendo errores de formato y publicación del reporte. BOM, CR aislado, comillas sin cerrar/multilínea y campos superiores a 131.072 caracteres se rechazan sin marcador de éxito. Alternativa descartada: aceptar parcialmente esas entradas e interpretar continuaciones por anchura, porque podía clasificar erróneamente un fragmento. Los errores de comillas cerradas y anchuras inesperadas siguen conservándose como registros inválidos, sin corrección.

El reporte se publica mediante enlace duro exclusivo tras escritura, flush/fsync y cierre de un archivo temporal en el destino. Alternativas descartadas: escribir directamente quality.json, porque podía quedar truncado con el nombre definitivo; o reemplazar un archivo existente. Consecuencia: se necesita un filesystem con soporte de enlaces duros; si falla, se termina sin publicar éxito. No se garantiza durabilidad ante corte de energía ni se modifica la política de conservar directorios parciales.

La integración real ya no se omite ante ausencia de dataset. Un runner explícito separa unitarias de integración y rechaza cualquier skip en la aceptación completa. Un oráculo de QA sin imports del pipeline verifica todos los registros y campos del reporte y detecta mutaciones temporales. La suite completa ejecutada terminó con 39 pruebas, cero fallos, errores u omisiones; tres corridas medidas y verificadas coinciden con los hashes oficiales. Evidencia en STATUS.md y contrato actualizado en PIPELINE.md. No se inició el diccionario de datos.

## 2026-10-19 — Diccionario preliminar y separación de evidencia semántica

Autorización existente: el usuario solicitó explícitamente construir diccionario, validación semántica, viabilidad y propuesta conceptual, manteniendo congelados src, tests y datos. No se registra autorización para implementar un modelo analítico ni una aprobación comercial de campos.

Decisión documental: mantener field_01–field_13 como nombres posicionales y proponer aliases candidatos sin implementarlos. Separar hechos de formato CONFIRMADOS de significados INFERIDOS o NO VERIFICADOS. Posición 7 se describe como código desconocido; marca sigue siendo una alternativa. Cantidad, moneda, precio unitario/importe efectivo y granularidad no se dan por confirmados. Motivo: no se recuperó un encabezado/diccionario primario de la edición y la evidencia local no permite identificarlos inequívocamente.

Decisión: conservar las cortas pendientes. Las omisiones {5,6}, {5,7} y {6,7} son compatibles con el mismo patrón de campos vacíos; 999 coincidencias de grupo/fecha/usuario apoyan parte de la correspondencia, pero no distinguen el bloque omitido. Alternativa descartada: elegir una alineación por conveniencia de un esquema analítico.

Consecuencias: perfil descriptivo de posiciones/códigos viable; indicadores comerciales condicionales o no soportados según ANALYTICS_FEASIBILITY.md. La recomendación técnica es GO CON CONDICIONES únicamente para revisión conceptual y NO GO para un modelo definitivo o métricas sin cerrar sus bloqueos. Es una recomendación del equipo en esta entrega, **no aprobación del usuario ni cierre semántico**.

Evidencia: ejecución de docs/semantic_profile.py en solo lectura, E01–E09 en SEMANTIC_VALIDATION.md; S01–S05 documentan acceso primario, períodos contradictorios y pendientes de licencia. Se conservaron hashes de 15 archivos protegidos, incluidos original, salidas v1, src y tests. No se reejecutó ni cambió el pipeline. Ejemplos documentales enmascaran completamente identificadores; no se guardan filas de clientes.

## 2026-10-19 — Preparación documental del portfolio público

El usuario autorizó preparar el proyecto para una futura publicación pública bajo PaulaCe3: código y materiales originales de PLATHEL con derechos reservados y sin licencia open source. Se creó COPYRIGHT.md, limitado a materiales propios, que distingue los derechos de REES46 y los permisos del servicio de alojamiento. No se eligió una licencia open source ni se incorporaron materiales ajenos como propios.

Decisión: presentar el estado actual en README, retirar rutas personales y detalles locales innecesarios y conservar evidencia agregada de auditoría. Las instrucciones por defecto del clon público usan --unit-only, porque datos y baseline oficial permanecen excluidos; no se sustituyen pruebas de integración por omisiones silenciosas ni se atribuyen al clon público las 39 pruebas históricas.

Se reforzaron exclusiones de datos reubicados, procesados, archivos comprimidos, credenciales, logs, cachés y configuración local. Los marcadores .gitkeep existentes se mantienen. Las plantillas de entorno futuras se excluyen por defecto hasta revisión explícita. Alternativa descartada: confiar solamente en la ubicación actual del dataset o en que un archivo «de ejemplo» no contiene credenciales.

Límites expresos de autorización: no modificar datos, src o tests; no instalar dependencias; no inicializar Git, crear commits/repositorios ni hacer push. La preparación no implica que exista un remoto ni que se haya aprobado el cierre semántico. La identidad pública de commits se elegirá al autorizar la inicialización; se recomienda email noreply configurado solo en este repositorio para no alterar otros proyectos.

## 2026-10-20 — Consolidación documental y puertas semánticas

Decisión: incorporar E10/S06/S07 y usar CONFIRMADO, PROVISIONAL y NO RESUELTO por afirmación; conservar por separado hechos técnicos y significado comercial. S06 resuelve granularidad declarada, asociación slug/ID y condiciones publicadas; no resuelve posiciones, cantidad, moneda, pago ni mapeo de edición interna a pública. Las tres omisiones equivalentes permanecen sin selección y los 2.589 excedentes se preservan.

Motivo: nuevas fuentes primarias y contraste independiente de hipótesis; ver [validación](SEMANTIC_VALIDATION.md) y [fuentes](DATA_SOURCES.md). Alternativas descartadas: asumir quantity/price/brand por analogía, deduplicar o alinear cortas porque tres imputaciones de vacíos resultan iguales. Igual resultado de valores no identifica la procedencia de la ausencia.

Se documentan escenarios A/B/C sin ejecutarlos ni escoger supuesto. GO CON CONDICIONES exclusivamente conceptual; NO GO para KPIs o modelo definitivo hasta cerrar cada requisito. No se cierra Data Engineering. Se justificaron antes de editar los cambios mínimos de README y referencias de AGENTS/COPYRIGHT, para evitar contradicciones sobre acceso y permisos. La auditoría y el estado históricos se conservan identificados como antecedentes. Cambios únicamente locales, sin commit/push; ningún cambio al pipeline, pruebas, datos ni configuración Git.

## 2026-10-20 — Capa técnica de evidencia SQLite

Autorización posterior: implementar una capa independiente de normalización v1 con SQLite/biblioteca estándar; añadir módulo, CLI y pruebas nuevos sin modificar código ni pruebas anteriores. Modelo técnico: archivo, ocurrencia, campo original posicional, línea vacía, manifiesto de importación y propiedades de calidad. No incluir hipótesis semánticas en el núcleo: no existe contrato ejecutable validado.

Decisión: reconstruir fuente/hash desde raw_text, terminadores y líneas vacías; recalcular todos los agregados de quality.json. Cargar transaccionalmente en staging, publicar por enlace exclusivo y rechazar destinos distintos. Una repetición compara esquema y todas las tablas contra una carga nueva, sin confiar solo en manifiestos. No deduplicar, alinear ni convertir valores en tipos comerciales. Identidad técnica no equivale a autenticidad externa.

Alternativas descartadas: cargar JSON sin validar contenido, usar INSERT OR IGNORE que oculte pérdidas, sobrescribir una base existente o importar el pipeline como validador del cargador. El esquema conserva texto y estados inválidos documentados por v1; un registro inválido preservado no es una entrada JSON incompatible.

Consecuencias: espacio adicional para staging y costo de una carga completa al repetir; memoria proporcional a textos distintos; requiere enlaces duros y uso sin escritores concurrentes. Bases/auxiliares/staging excluidos de Git. No se amplían permisos de datos ni se aprueban KPIs; Data Engineering y validación semántica siguen abiertos. Procedimiento y límites en [EVIDENCE_SQLITE.md](EVIDENCE_SQLITE.md).

## 2026-10-20 — Entrega vertical Aurelia sintética v1

Decisión autorizada: línea independiente de Data Warehouse en src/aurelia y data/aurelia, sin mover ni modificar normalización/evidencia REES46 y sin incorporar Olist. Generador propio determinista; distribuciones y casos contractuales originales, nunca resultados empresariales observados. No se añade licencia open source ni se publica ningún artefacto generado.

Contrato mínimo propio: pedidos, artículos y pagos; USD, centavos enteros, estados finitos, impuestos/descuentos/envío cero, devoluciones fuera de v1. Hechos separados fact_item/fact_payment con fecha del pedido y dimensiones mínimas. No fecha ficticia de pago, asignación de pagos a artículos, SUM(DISTINCT), ingreso contable o información personal.

Política de calidad: cualquier rechazo de registro impide integrar el lote completo; se publica una base explícitamente REJECTED con staging íntegro y motivos, código CLI 1. Fallo operativo/hash/manifiesto impide publicar base nueva. Repetición compara esquema y todas las tablas, sin alterar un destino diferente. Se prefirió snapshot por base a una gestión incremental prematura. Se exige un escritor por destino; no se garantiza durabilidad del directorio ante corte de energía.

Alternativas descartadas: unir artículos y pagos en detalle, deduplicar importes iguales, completar semántica REES46 con simulación o incorporar Olist pese al uso previsto. La demostración negativa de fan-out evidencia por qué las agregaciones independientes son necesarias. Pruebas y comandos en [AURELIA_DW.md](AURELIA_DW.md). Cambios locales para única evaluación funcional; no commit/push ni cierre global de Data Engineering.

## 2026-10-20 — Aurelia v2: ajustes físicos y financieros aditivos

Decisión autorizada: nuevo módulo/CLI v2 sin modificar archivos ni contratos v1. El generador reutiliza v1 para base/ byte a byte; el Warehouse construye una base nueva con todas las tablas históricas intactas y tablas de ajuste separadas. No migración silenciosa ni escritura sobre bases v1/REES46. Se conserva el modelo por snapshot; incremental/eventos de transición fuera de esta entrega.

Devolución física y reembolso financiero son entidades distintas: RECEIVED cuenta unidades, COMPLETED reduce capturado; REQUESTED reserva capacidad y estados fallidos/rechazados no consumen acumulados. Enlaces a artículos/pagos validados, moneda USD y enteros en centavos; límite por artículo, devolución, pago y pedido. RETURN exige recepción previa del mismo pedido; GOODWILL permite compensación sin devolución con límites financieros explícitos y sin asignación a productos. No se inventa timestamp de captura que v1 no proporciona.

Hechos separados y agregación por pago/artículo/pedido, sin fan-out ni SUM(DISTINCT). Dimensión de fecha de ajustes separada para preservar dim_date v1. Se descarta sobrescribir ventas o importes históricos para registrar ajustes. Un lote rechazado conserva staging/rechazos, sin integrar ajustes; las operaciones base válidas permanecen en el snapshot nuevo. Contrato y límites en [AURELIA_DW_V2.md](AURELIA_DW_V2.md). Todo local para evaluación funcional; no commit/push ni cierre de Data Engineering.

## 2026-10-21 — Orquestación y consumo Aurelia

Implementación aditiva autorizada sobre v2 sin modificar contratos, código o pruebas históricos. Paquete snapshot con seis vistas/CSV, aceptación desde fuentes, bloqueo de escritor cooperante y publicación local completa. Repetición reconstruye y compara todos los hashes. Productos es agregado, no dimensión; granularidades separadas, sin asignar reembolsos a productos ni inventar captura temporal. Oráculo Python independiente de los SELECT. Sin ledger, dashboard ni dependencias adicionales. Coste: reconstrucción completa; reproducibilidad entre runtimes y durabilidad ante corte de energía no garantizadas. [Garantías y límites](AURELIA_PIPELINE.md). Cambios locales para aceptación; sin commit/push ni cierre global de Data Engineering.

## 2026-10-21 — EDA sintético independiente

Autorizado análisis descriptivo desde seis exportaciones existentes, sin nuevas funcionalidades DE ni alterar código histórico. Biblioteca estándar, tablas CSV/JSON y gráficos SVG estáticos en data/aurelia/eda excluido. Granos separados y comprobación con vistas SQLite read-only; sin joins de hechos ni distribución de reembolsos a productos. Se documentan fórmulas, poblaciones ALL/PAID y limitaciones sintéticas. [EDA](AURELIA_EDA.md). Ocho pruebas ejecutadas con integración local requerida, sin skips; resultados locales para aprobación, sin commit/push.

## 2026-12-02 — Aceptación EDA y diseño semántico BI

Se formaliza por instrucción de la propietaria la aceptación del EDA sintético publicado en 5f5023e, usando ocho pruebas históricas y resultados existentes; sin reejecución del pipeline ni modificación del entregable DE aprobado. [Acta](EDA_ACCEPTANCE.md). Cierre EDA no significa aceptación de un modelo Power BI todavía no implementado.

Diseño: DimPedido compartida y FactPedido separada, cuatro hechos de detalle, DimProducto y calendario por fecha del pedido. Relaciones activas simples; sin joins ni filtros bidireccionales entre detalles. DimProducto se proyecta solo del código, no se reutiliza el agregado analytics_products como dimensión. Devolución→producto por lookup único de línea, sin atribuir reembolsos a productos. Guardas DAX devuelven BLANK ante contextos incompatibles; KEEPFILTERS conserva selección de estados. No introducir calendarios de evento hasta requerimiento y validación propios.

Alternativas descartadas: relacionar hechos de detalle, propagar producto a pagos mediante pedidos, sumar todo recorded_amount, ignorar filtros incompatibles devolviendo un total o reutilizar una fecha de pedido como captura financiera. Consecuencia: medidas financieras no admiten filtro producto; agregaciones de productos quedan físicas o de importe de línea. [Modelo](BI_SEMANTIC_MODEL.md), [catálogo](BI_MEASURES.md), [validación](BI_VALIDATION.md), [implementación](BI_IMPLEMENTATION.md).

Se ejecutó únicamente un contraste acotado de seis exportaciones/EDA y ocho consultas read-only SQLite. Código M y DAX especificados, no ejecutados; aceptación BI pendiente de Desktop. Sin modificar DE/EDA, datos o PDF corporativo, instalar dependencias, commit o push.

## 2026-12-02 — Implementación BI por PBIP/TMDL, TOM y ADOMD

Se implementa el modelo ya diseñado, sin rediseñar DE/EDA. Proyecto privado nuevo bajo data/aurelia/bi, seis consultas M referenciando los CSV existentes, nueve tablas totales, ocho relaciones y 30 medidas. Serialización TOM/TMDL oficial con bibliotecas incluidas en Power BI 2.160.1151.0; no instalación de pbi-tools/Tabular Editor ni edición binaria PBIX. Cultura del motor es-AR preservada, conversión de fuente en-US y UTC antes de retirar zona para dateTime TOM.

Se eligió Windows PowerShell/.NET Framework tras fallar carga SDK en PowerShell moderno; no se modificó ExecutionPolicy y los adaptadores usan comandos .NET directos, sin IEX. El control visual falló al inicializar: no se intentó automatización UI por PowerShell ni se afirmó guardado Desktop. Se aplicó TOM solo a la sesión nueva vacía identificada por PID/puerto/ID; refrescos posteriores exigen marcador Aurelia y no reemplazan otros modelos.

Evidencia: refresco Full, nueve particiones Ready, conteos/relaciones/calendario/visibilidad observados y 16 contrastes DAX coincidentes. V14/V16 quedan parciales hasta interacción y guardar/reabrir Desktop; no se eleva una consulta DAX a prueba de interfaz. No hace falta introducir manualmente 30 medidas. [Resultado](BI_RUNTIME_VALIDATION.md) y [cierre](BI_AUTOMATION.md). Sin dashboard, ML, datos nuevos, commit o push.

## 2026-12-03 ? Recuperaci?n del PBIP

Corregida la omisi?n del metadato PBIR version.json en el generador y proyecto privado. Verificada nueva generaci?n y repetici?n de los 16 contrastes DAX en la sesi?n abierta desde el PBIP reparado. No se modifica la definici?n sem?ntica. Se versiona la implementaci?n y evidencia documental sin declarar aceptaci?n Desktop completa ni publicar datos o cach?s.
