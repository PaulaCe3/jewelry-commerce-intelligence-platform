# Implementación BI v1 y validación real del motor

## Actualización — 2026-12-03 · Copia dashboard PLATHEL v2

Nueva sesión tras guardar/cerrar/reabrir: metadata_pass=true, 16/16 contrastes DAX, nueve tablas, ocho relaciones activas simples y 30 medidas. Siete hashes de entrada iguales al baseline EDA; 17 archivos de definición semántica idénticos a la fuente. Se inspeccionaron las tres páginas y se probaron navegación, filtros de producto/físicos y restablecimiento.

V14 queda confirmada por la propietaria según su solicitud. **V16 no está íntegramente aprobada:** el refresco de interfaz informa siete consultas bloqueadas por privacidad en FactDevolucion, paso Final (`Formula.Firewall`). Guardado y reapertura sí comprobados. El refresco Full TOM anterior no demuestra que Power Query Desktop supere su propia barrera de privacidad. No se desactivaron controles ni se alteró el modelo. El validador genérico sigue emitiendo manual_pending; este suplemento distingue los hechos posteriores de sus etiquetas genéricas. [Evidencias y limitaciones actuales](BI_DASHBOARD_PLATHEL.md).

## Informe histórico inicial

Fecha: 2026-12-02. Aurelia Jewelry es ficticia; todos los resultados son sintéticos. **Modelo implementado y procesado en el motor local; aceptación completa Desktop pendiente de V14/V16.** No es un dashboard ni una publicación a Power BI Service.

## Qué se implementó

Proyecto independiente: data/aurelia/bi/Aurelia_semantic_v1/Aurelia.pbip. Definición textual TOM/TMDL en Aurelia.SemanticModel/definition, con cinco hechos, DimPedido, DimProducto, DimFechaPedido y Medidas. Reporte contenedor PBIR con una página vacía, necesaria para abrir PBIP: ningún visual o dashboard diseñado.

Ocho relaciones activas many→one, filtro OneDirection dimensión→hecho, con columnas cotejadas contra la especificación. Seis consultas M staging compartidas sin tabla cargada; parámetro pExportFolder y función fnRead. Las 21 medidas públicas y nueve auxiliares están incorporadas con descripciones, carpetas, formatos USD/enteros y visibilidad. Datos y fuentes no se copiaron dentro del proyecto; las consultas referencian los seis CSV existentes.

El proyecto se generó en disco y pasó lectura/serialización/lectura del SDK TOM/TMDL de Microsoft. La ejecución se realizó aplicando esa definición mediante TOM a una **sesión nueva, inicialmente vacía**, identificada por PID/puerto/base local. No se certifica todavía la apertura normal del PBIP desde la interfaz ni su guardado Desktop: la ventana creada no pudo controlarse por el fallo de la herramienta visual. Estos hechos no se confunden con la carga y consultas reales que sí se completaron en el motor.

## Herramientas observadas

| Componente | Versión / resultado observado |
|---|---|
| Power BI Desktop, Microsoft Store | 2.160.1151.0 |
| Windows PowerShell / .NET Framework | 5.1.26100.9818; cliente utilizado para bibliotecas Microsoft existentes |
| TOM/ADOMD incluidos con Desktop | Microsoft.PowerBI.Amo.Core, Tabular, Tabular.Json, AdomdClient; AssemblyVersion 15.0.0.0 |
| TOM/TMDL | Serialización y deserialización real de nueve tablas/ocho relaciones; refresco Full completado |
| ADOMD | Consultas DAX ejecutadas contra msmdsrv local, hijo de la sesión nueva |
| pbi-tools / Tabular Editor | No se encontraron como comandos disponibles; no se instalaron |
| Control visual Windows | Inicialización falló: `failed to write kernel assets ... os error 3`, incluso tras reinicio/reintento del helper |

La carga de bibliotecas desde PowerShell moderno falló con acceso denegado; Windows PowerShell/.NET Framework sí cargó las bibliotecas instaladas. La política local impidió ejecutar un archivo .ps1: no se cambió ExecutionPolicy. Los adaptadores Python usan comandos .NET directos permitidos con powershell -Command, sin Invoke-Expression, descarga, instalación ni cambios de seguridad. No se usó automatización UI alternativa por PowerShell.

TOM rechazó inicialmente cambiar cultura/collation de la sesión. El adaptador preserva ambas; la cultura observada fue es-AR y sourceQueryCulture se mantiene en-US. La conversión de CSV es explícita y los importes siguen enteros. Los timestamps se normalizan a UTC antes de quitar el componente de zona para almacenarlos como dateTime TOM; no se convierte a hora local. Los campos siguen rotulados _utc y ocultos según el modelo.

Se corrigió también el verificador para leer State de la partición, no de Table; no se cambió ninguna medida para obtener un resultado esperado. Fallos de adaptación SDK no se contabilizan como validaciones aprobadas: las evidencias finales siguientes proceden de las ejecuciones posteriores satisfactorias.

## Resultados estructurales observados en el motor

| Tabla | Filas DAX observadas | Estado partición |
|---|---:|---|
| DimPedido | 30 | Ready |
| FactPedido | 30 | Ready |
| FactArticulo | 70 | Ready |
| FactPago | 35 | Ready |
| FactDevolucion | 5 | Ready |
| FactReembolso | 7 | Ready |
| DimProducto | 3 | Ready |
| DimFechaPedido | 365 | Ready |
| Medidas | 1 | Ready |

Calendario DataCategory=Time y Date.IsKey=true observados; ocho expresiones compartidas (seis staging, función y parámetro). Nueve auxiliares ocultos y 21 medidas públicas con descripción; relaciones exactas por tabla/columna, cardinalidad y dirección comprobadas. El motor añade columnas técnicas internas de número de fila; no son datos de negocio ni tablas adicionales del diseño.

## Resultados funcionales esperados y observados

Las 21 medidas se evaluaron en el caso global y coincidieron con el catálogo. Se ejecutaron otros contextos mediante TREATAS, DATESBETWEEN, SUMMARIZECOLUMNS y REMOVEFILTERS. BLANK se registró como JSON null y se comparó como tal, no como cero.

| Caso | Esperado | Observado | Alcance |
|---|---|---|---|
| V01 | Pedidos 30; PAID 15; unidades 135/64; importe PAID/capturado 920; completado 14; neto 906; media 62.50; mediana 52.50 USD | Coincide; además las restantes medidas globales del catálogo | APROBADO motor |
| V02 | OPEN: pedidos 10, PAID/importes PAID/financieros 0 | Coincide | APROBADO motor |
| V03 | CANCELLED: pedidos 5, PAID/importes PAID/financieros 0 | Coincide | APROBADO motor |
| V04 | RING: unidades 74, PAID 39, importe líneas PAID 640 USD, pedidos con artículos 30, recibidas 2; cabecera/financieros BLANK | Coincide | APROBADO motor |
| V05 | PENDANT: unidades 25, PAID 11, importe 120 USD, pedidos con artículos 14, recibidas 0; financieros BLANK | Coincide | APROBADO motor |
| V06 | Devolución REQUESTED: evento 1, nominal 1, recibidas 0, pendientes 1, neto/pedidos BLANK | Coincide | APROBADO motor |
| V07 | Reembolso REQUESTED: evento 1, completado 0, pendiente/comprometido 2 USD; capturado/neto BLANK | Coincide | APROBADO motor |
| V08 | Pago FAILED: capturado 0; reembolso/neto BLANK | Coincide | APROBADO motor |
| V09 | Fecha pedido 01–15 enero: 15 pedidos, 385/14/371 USD | Coincide | APROBADO motor |
| V10 | Fecha pedido 16–30 enero: 15 pedidos, 535/0/535 USD | Coincide | APROBADO motor |
| V11 | 2025-02-01: conteo/capturado/neto 0; media BLANK | Coincide | APROBADO motor |
| V12 | RING + PAID: unidades 39, importe líneas 640 USD, pedidos con artículos 15, recibidas 2; financieros BLANK | Coincide | APROBADO motor |
| V13 | Producto + estado reembolso: 21 medidas públicas BLANK | Coincide | APROBADO motor |
| V14 | Neto BLANK con producto; 906 USD al quitar filtro | Coincide vía REMOVEFILTERS | PARCIAL: interacción Borrar selección pendiente |
| V15 | Unidades 36/25/74 y total 135; pedidos distintos por producto 19/14/30 y total 30 | Coincide; no suma 63 como total de pedidos | APROBADO motor |
| V16 | Tras refresco/reconexión: 30 pedidos, 920/14/906 USD; además guardar/cerrar/reabrir Desktop | Refresco Full y reconexión coinciden; falta el ciclo Desktop | PARCIAL |

**16 contrastes DAX correctos; 14 casos completos en motor y dos parciales.** No informar “V01–V16 totalmente aprobados”. V14 y V16 incluyen acciones adicionales que una consulta DAX por sí sola no demuestra.

## Reproducibilidad y evidencia privada

Generación y serialización también se ejecutaron en un segundo directorio de comprobación Aurelia_codegen_check, sin datos nuevos. Los TMDL del proyecto principal, sincronizados con la serialización TOM observada, son idénticos a esa regeneración independiente. No es una prueba de apertura/guardado del cliente Desktop.

En data/aurelia/bi/Aurelia_semantic_v1/qa, excluido de Git:

- observed.json: metadatos/estados/conteos y resultados reales de ADOMD.
- validation_requests.json: consultas y valores esperados de cada caso.
- validation_results.json: comparación esperado/observado y pendientes manuales.
- refresh.json: confirmación del refresco TOM y fecha UTC del runtime.

engine_snapshot conserva la definición serializada por TOM del modelo que respondió las consultas. No publicar esos directorios ni el proyecto: contienen rutas locales y potenciales cachés. No se generó ni editó directamente un binario PBIX.

## Protección y comprobación final

Ejecutado al cierre: 28 archivos históricos versionados de src/tests/tools idénticos a HEAD; hashes de ambos PDF corporativos coinciden con su QA previo. Siete hashes de entradas Aurelia (seis CSV y SQLite) coinciden con el EDA y se conservaron durante la validación. Los 59 archivos BI generados están excluidos de Git; enlaces internos resuelven, scripts Python parsean y git diff --check no devuelve errores. Sin modificaciones a DE/EDA, fuentes o entregable aprobado, instalaciones, commit o push.

No se encontró un PBIX dentro del repositorio al inspeccionarlo; no se abrió ninguno existente. No se afirma haber verificado el hash de un original guardado fuera del repositorio. El trabajo de ejecución se limitó al motor hijo del nuevo proceso Desktop y al proyecto privado generado.

## Qué falta exclusivamente de forma manual

Ver [guía automática y cierre manual](BI_AUTOMATION.md). La intervención se limita a comprobar la interfaz, interacción de filtro V14 y guardar/reabrir/refrescar V16 en un archivo nuevo. No hace falta introducir 30 medidas o seis consultas a mano. Hasta completar esos pasos, **modelo implementado y motor validado, aceptación Desktop final pendiente**.

## Fuentes oficiales para la vía utilizada

[Proyectos Power BI y model authoring](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [carpeta de modelo semántico](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset), [TMDL y serializador TOM](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview), [contenedor PBIR](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report). Son referencias de compatibilidad de herramientas, no sustitutos de la evidencia ejecutada localmente.

## 2026-12-03 ? Recuperaci?n y nueva ejecuci?n

La sesi?n temporal anterior qued? bloqueada al guardar. La apertura del PBIP persistido revel? que faltaba Report/definition/version.json. Se incorpor? el metadato PBIR versionMetadata 1.0.0, version 2.0.0, contrastado con un informe local de Desktop, y se corrigi? build_project.py. El generador produjo ese archivo en un nuevo destino privado de prueba. La usuaria abri? el proyecto y actualiz? las fuentes mediante Desktop; la sesi?n resultante marcada Aurelia volvi? a dar metadata_pass=true y 16/16 contrastes DAX mediante validate_runtime.py. No se certifica la interacci?n V14 ni un nuevo ciclo completo de guardar, cerrar, reabrir y actualizar V16. No se cambi? ninguna medida ni fuente para obtener estos resultados.
