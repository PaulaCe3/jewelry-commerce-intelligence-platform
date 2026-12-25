# Cierre V16 de actualización en Power BI Desktop

Fecha de ejecución: 2026-12-22. Aurelia Jewelry es ficticia y todas las fuentes son sintéticas.

## Dictamen

**V16 APROBADO para el ciclo local de Power BI Desktop.** La copia independiente `data/aurelia/bi/Aurelia_editorial_v3_es_v16_final/Aurelia.pbip` completó actualización, guardado, cierre, reapertura y una segunda actualización sin `Formula.Firewall`. No se desactivaron ni relajaron los controles de privacidad.

El alcance aprobado es Desktop local. No prueba Power BI Service, gateway ni actualización programada.

## Corrección acotada

La combinación anterior exponía seis consultas binarias independientes. La corrección conserva el parser, las tablas de staging y las consultas de negocio, pero agrupa las seis lecturas bajo una sola frontera `Folder.Contents(pExportFolder)`. La expresión `srcAurelia` selecciona cada CSV por nombre y entrega su contenido binario a `fnRead`; no queda ningún `File.Contents` directo.

Solo cambian `expressions.tmdl` y el orden de consultas de `model.tmdl` en una copia privada nueva. El reporte aprobado, relaciones, tablas, medidas, cálculos y entregables corporativos permanecen intactos.

## Evidencia ejecutada

- Power BI Desktop `2.161.851.0`.
- Actualización inicial: completada.
- Guardar, cerrar y reabrir: completados.
- Actualización después de reabrir: completada sin consultas bloqueadas.
- Sesión de validación posterior: `localhost:49419`, base `a9dacfaa-7cc7-4226-b455-a6677ff872e2`, PID `27160`; identificadores efímeros, no reutilizables.
- Metadatos: nueve tablas, ocho relaciones y particiones `Ready`.
- DAX: `28/28` contrastes coincidentes.
- Integridad: siete hashes de entradas coincidentes antes y después.
- Preservación: todos los hashes del reporte coinciden con editorial v3; toda la definición semántica fuera de `expressions.tmdl` y el orden de consultas coincide con la fuente.

La evidencia completa queda excluida de Git en `data/aurelia/bi/Aurelia_editorial_v3_es_v16_final/qa/v16_closure_evidence.json`, junto con solicitudes, observaciones y resultados del validador. El generador reproducible es `tools/bi/fix_v16_privacy.py`.
