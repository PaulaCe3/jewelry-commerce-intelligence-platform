# Implementación en Power BI Desktop — modelo semántico v1

**Vía automatizada implementada el 2026-12-02:** [generación PBIP/TMDL, ejecución TOM/ADOMD y cierre manual](BI_AUTOMATION.md). [Resultados reales](BI_RUNTIME_VALIDATION.md): 16 contrastes DAX correctos, con V14/V16 parciales. Los pasos siguientes se conservan como alternativa manual y referencia del diseño; no es necesario introducir individualmente sus consultas y medidas. No crear dashboard. Trabajar en un PBIX nuevo, sin sobrescribir la validación preliminar existente. [Modelo](BI_SEMANTIC_MODEL.md), [medidas](BI_MEASURES.md) y [validación](BI_VALIDATION.md).

## 1. Preparar una copia de trabajo BI

Usar el paquete existente data/aurelia/runs/seed42-orders30, sin regenerarlo. Confirmar que exports/ contiene exactamente las seis exportaciones del [contrato](AURELIA_PIPELINE.md). No importar inputs/ ni mezclar paquetes o semillas. Guardar el futuro PBIX solo bajo data/aurelia/bi/ (excluido de Git), con nombre nuevo. No publicar a Service en esta etapa.

En un archivo nuevo desactivar creación automática de relaciones y Auto date/time; los nombres de menús pueden variar por versión. Usar Transformar datos antes de cargar. Crear parámetro de texto pExportFolder con la carpeta local exports, **sin guardar la ruta personal en documentación o scripts publicables**. Cambiar tipos con cultura explícita, evitando que la configuración regional interprete importes o fechas.

## 2. Importar las seis consultas staging

Obtener datos → Texto/CSV para cada archivo, delimitador coma, UTF-8; Transformar datos. Nombrar stgOrders, stgItems, stgProducts, stgPayments, stgReturns y stgRefunds. Deshabilitar Habilitar carga de estas seis consultas. Mantenerlas disponibles para Referencia; no usar Duplicar para crear fuentes desconectadas de transformaciones.

Alternativa para la lectura: consulta en blanco con Editor avanzado; repetir cambiando el nombre contractual. Este bloque solo lee, promueve encabezados y no hace conversiones implícitas:

```powerquery
let
    Source = Csv.Document(
        File.Contents(pExportFolder & "/analytics_orders.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    Headers
```

Contrastar nombres y orden de columnas con VIEWS de src/aurelia/analytics.py y la tabla de [AURELIA_PIPELINE.md](AURELIA_PIPELINE.md). Error, no corrección silenciosa, ante columnas faltantes o adicionales. No eliminar duplicados, reemplazar errores por cero, rellenar fechas vacías ni unir por coincidencia aproximada.

Tipos en staging:

- order_id, product_code, return_id, refund_id, estados, motivo y currency: texto; conservar ceros/forma original. return_id vacío en reembolsos → null.
- synthetic, item_no, payment_no, columnas terminadas en _cents, quantity, event_quantity y todas las columnas de unidades/conteos: entero de 64 bits. No precios decimales ni float.
- order_date: Date mediante Date.FromText con formato yyyy-MM-dd. Timestamps no vacíos: DateTimeZone.FromText para preservar UTC; vacíos de received_at_utc/completed_at_utc → null. No convertirlos a hora local y después derivar OrderDate.
- Validar synthetic=1 y currency=USD en todas las filas. No sumar registros de moneda distinta ni renombrarla a USD.

Conteos previos a cargar: 30/70/3/35/5/7 respectivamente. Activar perfil de datos de toda la muestra, no solo asumir tipos por encabezado. Error de conversión detiene esta implementación.

## 3. Crear proyecciones con Referencia

Cada bloque se pega como consulta en blanco o referencia usando los nombres exactos.

### DimPedido

```powerquery
let
    Source = Table.SelectColumns(stgOrders,
        {"order_id", "order_status", "order_date", "order_at_utc"}),
    Renamed = Table.RenameColumns(Source, {{"order_date", "OrderDate"}}),
    Typed = Table.TransformColumnTypes(Renamed, {{"OrderDate", type date}}),
    Unique = Table.RowCount(Table.Distinct(Typed, {"order_id"})) = Table.RowCount(Typed),
    Checked = if Unique then Typed else error "DimPedido: order_id duplicado"
in
    Checked
```

Table.Distinct se usa solo para comparar conteos y detectar duplicados; el resultado cargado es Typed, no una deduplicación reparadora. También comprobar claves vacías/nulas y estados finitos. Se esperan 30 filas.

### FactPedido

```powerquery
Table.SelectColumns(stgOrders,
    {"order_id", "expected_item_cents", "original_captured_cents",
     "posted_refund_cents", "committed_refund_cents", "net_captured_cents", "returned_units"})
```

Los cinco campos de conciliación después de expected_item_cents se mantienen ocultos como controles; ninguna medida monetaria pública de pagos debe sumarlos además del hecho de pagos.

### FactArticulo y FactPago

```powerquery
// Consulta FactArticulo
Table.RemoveColumns(stgItems, {"synthetic", "currency", "order_at_utc", "order_status"})
```

```powerquery
// Consulta FactPago
Table.RemoveColumns(stgPayments, {"synthetic", "currency", "order_at_utc", "order_status"})
```

Se preservan 70 y 35 filas. El estado del pedido común viene de DimPedido, no de slicers duplicados en hechos. Claves compuestas de detalle se validan pero no requieren una columna concatenada para relaciones.

### DimProducto

```powerquery
let
    Source = Table.SelectColumns(stgProducts, {"product_code"}),
    Unique = Table.RowCount(Table.Distinct(Source)) = Table.RowCount(Source),
    Checked = if Unique then Source else error "DimProducto: codigo duplicado"
in
    Checked
```

Tres filas, sin medidas. Confirmar que cada product_code de stgItems existe aquí y que no hay blancos. Dejar el agregado original stgProducts sin carga, para control. No llamarlo dimensión mientras conserve ordered_units/paid_item_cents y demás medidas.

### FactDevolucion: enriquecimiento many-to-one controlado

Con order_id texto e item_no entero en ambas consultas:

```powerquery
let
    Source = Table.RemoveColumns(stgReturns, {"synthetic", "currency"}),
    ItemKeys = Table.SelectColumns(stgItems, {"order_id", "item_no", "product_code"}),
    Unique = Table.RowCount(ItemKeys) =
        Table.RowCount(Table.Distinct(ItemKeys, {"order_id", "item_no"})),
    CheckedKeys = if Unique then ItemKeys else error "Clave de articulo no unica",
    Joined = Table.NestedJoin(Source, {"order_id", "item_no"},
        CheckedKeys, {"order_id", "item_no"}, "Item", JoinKind.LeftOuter),
    ExactlyOne = List.AllTrue(List.Transform(Joined[Item], each Table.RowCount(_) = 1)),
    CheckedJoin = if ExactlyOne then Joined else error "Devolucion sin una linea unica",
    Expanded = Table.ExpandTableColumn(CheckedJoin, "Item", {"product_code"}, {"product_code"}),
    CheckedCount = if Table.RowCount(Expanded) = Table.RowCount(Source)
        then Expanded else error "Expansion altero la cantidad de devoluciones"
in
    CheckedCount
```

Cinco filas y la misma suma de todas las medidas originales. No unir por pedido solo. Este enriquecimiento permite medidas físicas por producto; no se aplica a FactReembolso.

### FactReembolso

```powerquery
Table.RemoveColumns(stgRefunds, {"synthetic", "currency"})
```

Siete filas; return_id puede ser null para GOODWILL. No expandir productos ni importar importes de pagos mediante un merge de detalles.

## 4. Crear calendario y contenedor DAX

Cerrar y aplicar; solo siete tablas derivadas anteriores deben estar cargadas (cinco hechos, DimPedido y DimProducto). Crear Nueva tabla:

```dax
DimFechaPedido =
VAR Inicio = DATE(YEAR(MIN(DimPedido[OrderDate])), 1, 1)
VAR Fin = DATE(YEAR(MAX(DimPedido[OrderDate])), 12, 31)
RETURN
    ADDCOLUMNS(
        CALENDAR(Inicio, Fin),
        "Anio", YEAR([Date]),
        "MesNumero", MONTH([Date]),
        "AnioMes", FORMAT([Date], "yyyy-MM"),
        "AnioMesOrden", YEAR([Date]) * 100 + MONTH([Date])
    )
```

Esperado: 365 filas de 2025, sin blancos/duplicados/huecos. Date como Date, no DateTimeZone. Marcar como tabla de fechas, columna Date. Ordenar AnioMes por AnioMesOrden. No son 365 observaciones de negocio: solo 30 días tienen pedidos.

```dax
Medidas = DATATABLE("Auxiliar", INTEGER, {{0}})
```

Ocultar Auxiliar; no crear relación. Total: ocho tablas de datos más Medidas. Crear exactamente las ocho relaciones de [la especificación](BI_SEMANTIC_MODEL.md); verificar Activa, 1:* y Simple. DimPedido→FactPedido también Simple y 1:*, aunque la muestra sea única a ambos lados. Eliminar cualquier relación automática adicional. No activar Both para conseguir que una tarjeta cambie con producto.

## 5. Incorporar medidas

Vista de consultas DAX: pegar [MEASURES.dax](bi/MEASURES.dax). Ejecutar y comparar con [el catálogo](BI_MEASURES.md). Si la versión ofrece Update model with changes/CodeLens, incorporar las medidas al modelo; no sobrescribir medidas de otro PBIX. Guardar y reabrir para confirmar persistencia.

Alternativa compatible: Nueva medida para cada definición, `Nombre = expresión`, empezando por los nueve auxiliares. DEFINE y EVALUATE son sintaxis de consulta, no se pegan como una medida individual. Asignar formatos y descripciones del catálogo; ocultar auxiliares. Los nombres deben coincidir exactamente.

No usar SUM implícita desde columnas base ni FORMAT para convertir medidas monetarias en texto. Las columnas de importes y claves se ocultan al autor de informes; los estados locales son los únicos atributos de hechos habilitados para filtros comunes de esta especificación. IDs y fechas de evento quedan ocultos; no añadir slicers de esos campos sin extender la matriz y guardas.

## 6. Validar, sin diseñar dashboard

Ejecutar [VALIDATE.dax](bi/VALIDATE.dax) en consulta DAX después de persistir las medidas. Son tablas técnicas de aceptación, no un informe final. Contrastar globales, filtros positivos, filtros incompatibles, fecha sin pedidos y ausencia de doble conteo con [BI_VALIDATION.md](BI_VALIDATION.md).

Guardar evidencia local: versión Desktop, fecha, conteos, captura de relaciones, salidas de consultas y resultado de cada caso. No marcar probado por haber leído el DAX o simulado su aritmética en Python. No aceptar BLANK como cero: el primero puede ser una protección de incompatibilidad.

Guardar el PBIX nuevo bajo data/aurelia/bi/ y confirmar exclusión antes de compartir. Si falla cualquier control, detener aceptación BI, corregir únicamente la capa BI y repetir los casos afectados. No regenerar el Warehouse como reparación automática. No publicar PBIX/datos ni diseñar dashboard todavía.

## Referencias de implementación

[Microsoft: consultas DAX y persistencia de medidas](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view), [calendario](https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables), [esquema estrella y roles](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema). Guía consultada al 2026-12-02; interfaces pueden variar. Código M y DAX ya procesado en el motor local mediante la vía automatizada. Los bloques manuales de esta guía no se introdujeron por UI; falta certificar interacción y guardado/reapertura Desktop. En la implementación TOM los timestamps se convierten a UTC y se retira la zona para almacenarlos como dateTime, sin desplazar a hora local.
