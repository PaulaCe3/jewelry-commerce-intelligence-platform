# Aurelia Jewelry | Data Science

Demostración sintética independiente, versión v1. El generador no consume fuentes externas. Los resultados describen el experimento y no constituyen evidencia comercial.

## Simulación

208 semanas completas desde enero de 2022, 24 SKU en cuatro categorías y 2.500 identidades ficticias. Cuatro ciclos aproximados permiten reservar uno para prueba y otro para selección. Productos de baja rotación, llegadas Poisson, tendencia suave, variación anual, fin de semana y promociones aleatorias. Cada llegada solicita una unidad. La capacidad limita pedidos aceptados y la cancelación ocurre después. En la corrida base hubo 42.386 pedidos aceptados y 13.304 unidades solicitadas sin atención. Reducir la capacidad al 70 % dio 33.951 pedidos y 21.739 unidades sin atención con la misma demanda latente. Los rangos y probabilidades son supuestos, no estimaciones de Aurelia.

## Demanda

La categoría semanal reduce intermitencia y conserva granularidad útil para un horizonte de cuatro semanas. Se evalúan por separado la demanda latente, observable únicamente en simulación, y los pedidos aceptados antes de cancelaciones. Ninguna de estas series equivale a ventas netas. Se comparan último valor, misma semana de hace 52 semanas y promedio de ocho semanas. Para cada serie el modelo se fija por MAE en 13 orígenes y se evalúa en los 13 siguientes. Cada origen usa solo su historial. Los rangos son empíricos, con el percentil 90 del error absoluto de selección y cobertura medida en prueba. No incorporan promociones futuras ni garantizan cobertura.

| Categoría | Modelo seleccionado | MAE frente al ingenuo | Cobertura |
|---|---|---:|---:|
| Anillos | Promedio 8 semanas | 8,19 frente a 9,94 | 98 % |
| Collares | Promedio 8 semanas | 8,23 frente a 10,33 | 96 % |
| Aros | Ingenuo | 9,02 frente a 9,02 | 90 % |
| Pulseras | Promedio 8 semanas | 8,68 frente a 9,65 | 90 % |

El estacional obtuvo 8,77 en aros en prueba. Ese dato no se usó para cambiar el modelo. La segunda semilla cambió la selección de tres categorías y la cobertura bajó hasta 77 %. Los JSON incluyen MAE, WAPE cuando el total real es positivo, sesgo pronóstico menos observado, ceros, promociones y los cuatro pronósticos con sus rangos.

## Clientes

Ventana de 365 días con pedidos sin cancelación y seguimiento completo. Se excluyen clientes sin compras elegibles. Recencia en días, frecuencia de pedidos, gasto simulado y proporción en promoción. Se aplica logaritmo a recencia, frecuencia y gasto. K-means y Ward se compararon con escalado estándar y robusto, entre dos y cinco grupos. Cada solución se evalúa por silhouette y ARI mediano de cinco submuestras del 80 %, reescaladas y ajustadas por separado.

K-means robusto de tres grupos obtuvo la mayor separación en ambas semillas. Silhouette 0,423/0,428 y ARI 0,991/0,952 en 2.077/2.084 compradores elegibles. Los perfiles medianos se pueden interpretar mediante actividad, gasto y afinidad a promociones. La estructura podría reflejar la escala y el generador. La estabilidad mide sensibilidad a remuestreo, no persistencia temporal ni valor comercial.

## Cancelación

Predicción al crear el pedido. Positivo si hay cancelación en los siete días siguientes. Se excluyen observaciones sin siete días completos antes de cada corte. En la semilla 42 hubo 24.684 pedidos de entrenamiento, 8.406 de validación y 8.723 de prueba. Regresión logística sobre importe, promoción, envío prometido y canal frente a probabilidad constante de entrenamiento. El umbral minimiza en validación un costo ilustrativo de 4 por falso negativo y 1 por falso positivo. El test se mantiene separado.

En prueba, prevalencia 6,44 %. Average precision 0,091 frente a 0,064 y ROC-AUC 0,598 frente a 0,500. Brier 0,05985 frente a 0,06028. La calibración por bandas está en los resultados. Ambas reglas emitieron cero alertas, dejaron 562 cancelaciones sin detectar y tuvieron costo 2.248. La precisión es indefinida sin alertas y se registra como cero por convención. La segunda semilla mostró la misma falta de mejora operativa.

## Reproducción y portfolio

```powershell
py -3.13 -B tools/ds/run.py --output data/aurelia/ds/nueva-corrida
py -3.13 -B tools/ds/test_experiments.py
```

Las versiones directas probadas están en `tools/ds/requirements.txt`. La corrida guarda JSON agregados y tres gráficos en un destino privado nuevo. El caso de portfolio demuestra evaluación temporal de pronósticos, comparación de perfiles y evaluación de riesgo con costos explícitos. La evidencia respalda la demostración sintética de las tres técnicas. No respalda decisiones comerciales ni un sistema de alertas.

El notebook `tools/ds/experiments.ipynb` explica las tres entradas de análisis. El Word editable se construye con `build_report.py` y la dependencia en `requirements-report.txt`. `export_pdf.py` toma ese Word, las fuentes locales y el ejecutable de Chrome para generar la edición PDF. Se inspeccionaron las tres páginas del PDF, con tipografía y gráficos. La paginación nativa del Word queda pendiente de revisión. Pasaron 3 pruebas DS y 24 de regresión v2. La auditoría del índice Aurelia fue limpia y el respaldo local verificado se limitó a sus fuentes registradas y herramientas de memoria.
