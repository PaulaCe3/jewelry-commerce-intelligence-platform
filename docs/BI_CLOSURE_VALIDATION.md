# Registro de validación de cierre BI

Fecha: 2026-12-05. Caso exclusivamente sintético. Este registro complementa, sin reescribir, la evidencia histórica de [BI_VALIDATION](BI_VALIDATION.md).

> Actualización 2026-12-22: V16 quedó aprobado en una copia independiente mediante una única frontera `Folder.Contents`, con privacidad activa, ciclo completo tras reapertura y 28/28 contrastes DAX. Véase [BI_V16_CLOSURE.md](BI_V16_CLOSURE.md). La matriz siguiente conserva el resultado histórico del 05/12.

## Ejecución nueva

Sesión española reabierta desde el PBIP v3 guardado. Resultado: metadata_pass=true, dax_pass=28, dax_cases=28. El control de metadatos verifica las nueve tablas, ocho relaciones activas unidireccionales, calendario y 30 medidas. Todas las particiones observadas estaban Ready. Los 16 casos históricos están incluidos en los 28: no son 44 ejecuciones distintas.

Comando de validación ejecutado, con el puerto, ID y PID reales de esa sesión:

```powershell
python -B tools/bi/validate_editorial.py --server localhost:49335 --database dd3c59ae-f737-439c-94c2-5c959d8eb2a7 --project data/aurelia/bi/Aurelia_editorial_v3_es --pbi-pid 9676 --locale es
```

Salida completa del comando:

```text
{"metadata_pass": true, "dax_pass": 28, "dax_cases": 28, "manual_pending": ["V14 interaccion real Borrar seleccion", "V16 guardar, cerrar, reabrir y actualizar en Desktop"]}
```

Los identificadores locales de sesión caducan: no reutilizarlos para otra ejecución. Identificar una sesión propia con `python -B tools/bi/discover_runtime.py`. El campo genérico manual_pending del validador histórico se conserva sin alterar código; las acciones UI efectivamente comprobadas se registran aquí y en el acta.

## Matriz de resultados

| Control | Esperado | Observado / dictamen |
|---|---|---|
| V01 | Globales y conciliación exacta | Coincide; 30 pedidos, 920/14/906 USD |
| V02–V03 | Abierto/cancelado no generan capturas | Coincide: 10/5 pedidos; financieros 0 |
| V04–V05 | Producto permite artículos/físico, no finanzas | Coincide; Anillos 74/39/640; Colgantes recibidas 0 |
| V06–V08 | Estados locales y familias incompatibles | Coincide; BLANK según catálogo |
| V09–V10 | Dos períodos por fecha de pedido | 15 pedidos cada uno; netos 371/535 USD |
| V11 | Período sin pedidos | Sumas/conteos 0; distribución BLANK |
| V12–V13 | Filtros combinados y guardas | Coinciden valores e incompatibilidades |
| V14 DAX | Retirar producto restituye neto | BLANK antes; 906 después |
| V14 UI | Quitar filtro/restablecer | Confirmación histórica de propietaria; repetido Anillos y Recibida, con totales restituidos |
| V15 | Total distinto recalculado | 30 pedidos, no suma 19+14+30; 135 unidades |
| V16 DAX | Globales tras reapertura | Coincide; no prueba por sí solo el refresco |
| V16 persistencia | Guardar/cerrar/reabrir | APROBADO; snapshot y medidas disponibles |
| V16 actualización normal | Recargar tras reapertura sin error | NO APROBADO; privacidad bloquea siete consultas |
| Etiquetas | 11 contextos + cobertura | 12/12 correctos; sin Unmapped/blancos |
| Integridad Aurelia | Siete hashes del EDA iguales | Verificados antes/después por validador |
| Navegación | Tres páginas accesibles | Comprobado mediante botones nativos Desktop |
| Exportación | Tres páginas reales sin filtros | PDF nativo nuevo, revisado y usado en informe |

Pruebas editoriales 9/9 y regresión del dashboard 13/13: evidencia ejecutada en la entrega v3 del mismo día, no reejecutada para elaborar este documento. Las ocho pruebas EDA son históricas; no se ejecutaron de nuevo y no se modificaron.

## Artefactos y límites

Los JSON completos expected/observed, metadatos, PDF nativo y control editorial permanecen en el área privada ENTREGABLES. Se versionan este registro y el acta, sin registros individuales ni rutas personales. Se revisaron las tres capturas y las 12 páginas del informe. La evidencia del motor posterior al fallo demuestra coherencia del snapshot conservado, no éxito de recarga. [Dictamen acotado](BI_ACCEPTANCE.md).
