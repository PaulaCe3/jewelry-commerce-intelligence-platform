# Automatización del modelo semántico Aurelia

Fecha: 2026-12-02. [Resultados reales](BI_RUNTIME_VALIDATION.md). Sin dashboard, ML, datos externos, cambios DE/EDA, instalaciones, commit ni push.

## Proyecto disponible

data/aurelia/bi/Aurelia_semantic_v1/Aurelia.pbip, con TMDL y PBIR. La página de reporte está vacía: solo es el contenedor del proyecto. Modelo cargado y consultado en una sesión local nueva mediante TOM/ADOMD. La apertura/guardado en interfaz sigue sin certificarse; no confundir la existencia del proyecto con ese control.

Todos los artefactos privados están excluidos por /data/aurelia/**. No mover el PBIP, TMDL generado o cachés a una carpeta publicable: pExportFolder contiene la ruta de la máquina. Los scripts de tools/bi no llevan rutas personales; las resuelven en ejecución.

## Archivos reproducibles

| Script | Función / guarda |
|---|---|
| tools/bi/build_project.py | Genera PBIP/PBIR y metadatos desde VIEWS y el catálogo existente; destino nuevo, no sobrescribe. No genera CSV. |
| tools/bi/serialize_project.py | Convierte metadatos a TMDL con TOM instalado y realiza roundtrip. Retira solo su model.bim alternativo después del éxito. No sobrescribe TMDL existente. |
| tools/bi/discover_runtime.py | Lee versión y sesiones nuevas vacías o marcadas Aurelia; no abre PBIX ni modifica un modelo. |
| tools/bi/apply_runtime.py | Con --initialize-empty solo admite base vacía explícita. Sin ese flag solo refresca modelo Aurelia marcado. Verifica PID padre de msmdsrv y puerto local. |
| tools/bi/validate_runtime.py | Ejecuta ADOMD, verifica las nueve tablas, relaciones, medidas, 16 contextos DAX y registra esperado/observado. No modifica el motor ni fuentes; guarda evidencia y snapshot TMDL privado. |

Usar Python preexistente y Windows PowerShell 5.1/.NET Framework. No usar PowerShell moderno para cargar las DLL de esta instalación. No se cambia ExecutionPolicy ni se ejecuta un .ps1: el adaptador usa llamadas .NET directas, sin Invoke-Expression ni instalaciones. Requiere permisos normales de lectura de las bibliotecas existentes; si se deniegan, detenerse sin modificar ACL o seguridad.

## Reproducir la generación, sin reabrir Data Engineering

Desde la raíz, elegir una ruta BI que no exista:

```powershell
python -B tools/bi/build_project.py --output data/aurelia/bi/Aurelia_nueva_revision
python -B tools/bi/serialize_project.py --project data/aurelia/bi/Aurelia_nueva_revision
```

Los dos comandos se comprobaron con el directorio Aurelia_codegen_check. Solo generan definiciones, no ejecutan M o DAX. Ninguna apertura del PBIX original es necesaria. Usar exclusivamente los CSV existentes de seed42/orders30 o pasar --exports a otro paquete ya aceptado y revalidar sus resultados; los casos QA actuales están fijados al snapshot de referencia.

## Ejecutar contra el modelo abierto

La sesión temporal cambia de puerto/ID/PID al cerrar Desktop. Nunca reutilizar los valores de una ejecución anterior ni conectarse por conjetura a la primera instancia. Descubrir:

```powershell
python -B tools/bi/discover_runtime.py
```

Para el proyecto ya cargado y marcado, seleccionar una única sesión Aurelia y ejecutar:

```powershell
$info = python -B tools/bi/discover_runtime.py | ConvertFrom-Json
$candidatas = @($info.sessions | Where-Object { $_.aureliaMarker })
if ($candidatas.Count -ne 1) { throw 'Seleccionar explicitamente la sesion nueva de Aurelia' }
$sesion = $candidatas[0]
python -B tools/bi/apply_runtime.py --server $sesion.server --database $sesion.database --project data/aurelia/bi/Aurelia_semantic_v1 --pbi-pid $sesion.pbiPid
python -B tools/bi/validate_runtime.py --server $sesion.server --database $sesion.database --project data/aurelia/bi/Aurelia_semantic_v1 --pbi-pid $sesion.pbiPid
```

Esos adaptadores se ejecutaron satisfactoriamente en la sesión nueva de esta entrega. Si no hay motor, abrir el nuevo PBIP desde Desktop. Si abre correctamente con sus tablas y marcador, no aplicar --initialize-empty: solo refrescar y validar.

Si Desktop abre una sesión vacía en vez del proyecto, no se considera una apertura correcta del PBIP. Existe una vía soportada TOM para inicializar **esa nueva sesión vacía identificada explícitamente**, nunca el PBIX de validación: usar apply_runtime.py con --initialize-empty y los datos de esa sesión nueva obtenidos por discover_runtime. El flag exige cero tablas y no reemplaza ningún modelo con tablas. Esta fue la vía ejecutada para obtener la carga real en el motor durante esta entrega. La herramienta no puede verificar por UI que una ventana vacía pertenece a un archivo que el usuario desea conservar: esa selección debe ser explícita, sin elegir el original.

No hay comando de guardado binario PBIX ni manipulación de cache.abf. El guardado soportado en Desktop es parte del cierre manual.

## Intervención manual mínima

### Antes de guardar

La herramienta Windows no pudo inicializarse (os error 3 al escribir kernel assets); no se forzó UI por otra vía. En la sesión nueva de Power BI, comprobar que el panel de datos muestra las nueve tablas y que el modelo tiene las ocho relaciones simples. Si hay un diálogo de apertura pendiente, registrar su mensaje y no asumir que el PBIP se abrió. No aceptar solicitudes de privacidad/autenticación automáticamente.

El TMDL procesado está conservado en disco. Si hay dudas sobre la sesión o no coincide la estructura, parar y abrir el PBIP nuevo por Archivo→Abrir; no trabajar sobre el original. Los scripts no certifican la sincronización visual del cliente.

### V14: interacción real

En una página exclusivamente técnica de QA, añadir temporalmente un segmentador de DimProducto[product_code] y una tarjeta de Saldo neto capturado USD. No diseñar un dashboard. Seleccionar SIM-RING: tarjeta vacía; usar **Borrar selección**: 906 USD. Registrar ambos estados y que Seleccionar todo no sustituye necesariamente a Borrar selección. Retirar los controles al terminar o conservarlos solo en la copia privada de QA. El caso DAX equivalente ya pasó, pero no prueba el botón de la interfaz.

### V16: persistencia y reapertura

1. Guardar como archivo **nuevo** bajo data/aurelia/bi/, por ejemplo Aurelia_semantic_v1_verified.pbix, usando el propio Desktop. No seleccionar ni sobrescribir el PBIX original. Si el formato PBIP está disponible, se puede guardar como otro proyecto nuevo; no es obligatorio activar previews para completar la prueba con un PBIX nuevo.
2. Cerrar únicamente esa copia nueva, reabrirla y actualizar. Confirmar las nueve tablas, ocho relaciones y medidas; sin errores de origen o conversión.
3. Descubrir el nuevo puerto/ID/PID y ejecutar validate_runtime.py contra esa sesión marcada. Esperado: 16 contrastes DAX coincidentes y mismos resultados; los scripts no marcan la acción GUI como aprobada por sí solos.
4. Registrar ruta privada del archivo nuevo, fecha, versión, evidencia de reapertura y resultado del refresco. Solo entonces registrar V16 completo y, junto con V14, solicitar aceptación BI.

No falta introducir manualmente consultas, columnas, relaciones o medidas: ya están en la definición y motor validados. Lo pendiente es evidencia de interacción, guardado y reapertura del cliente. No declarar la aceptación BI completa hasta registrarla.

## Diferencias de tipos y cultura resueltas en la capa BI

El motor observa es-AR; conversiones de fuente siguen en-US. UTC se conserva usando SwitchZone(0) antes de RemoveZone, porque TOM almacena dateTime sin zona. Esto no mueve las fechas ni cambia los CSV. DimFechaPedido es el único calendario activo y sus filtros siguen siendo por fecha del pedido. El lookup producto de devolución conserva cinco filas, sin atribuir reembolsos financieros a producto.

## Fuentes oficiales

[Model authoring PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [TMDL/TOM](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview), [PBIR](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report). No se instalaron SDK adicionales ni se usaron utilidades no soportadas para editar binarios.

## Correcci?n de apertura ? 2026-12-03

El generador incluye ahora Aurelia.Report/definition/version.json (versionMetadata 1.0.0, version 2.0.0). Se comprob? la generaci?n en otro destino nuevo. Tras reparar el proyecto privado original, la apertura y actualizaci?n por Desktop permitieron repetir los 16 contrastes del motor satisfactoriamente. Mantener pendiente V14 y el ciclo completo V16.
