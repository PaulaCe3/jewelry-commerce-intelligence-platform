# Aurelia Jewelry | Data Science v2

Demostración sintética bajo el [protocolo aprobado](AURELIA_DS_V2_PROTOCOL.md). El simulador de v1 se reutilizó sin cambios. Las decisiones se guardaron en frozen.json antes de generar 137 y 293. Cada semilla se evaluó con capacidad 1,0 y 0,7. Los dos niveles de capacidad comparten la misma demanda latente por semilla.

## Demanda

La regresión armónica con tendencia y penalización ridge fue seleccionada para las ocho series. Estima nivel, pendiente y los coeficientes de seno y coseno con período 52. Minimiza suma de residuos cuadrados más la penalización L2, sin penalizar el intercepto. Se comparó con ingenuo, estacional, media de ocho semanas y suavizamiento exponencial de nivel con alfa 0,2. Se modeló el nivel porque la tendencia se representa explícitamente. ARIMA y ETS completo quedaron fuera de la búsqueda acotada acordada.

El diagnóstico registra cuantiles, asimetría, ceros diarios por SKU, correlación de promoción con demanda y de capacidad con pedidos, pendiente semanal y autocorrelación a rezagos 1 y 52. Los residuos de evaluación incluyen correlación a rezago 1. Las asociaciones reflejan mecanismos simulados. No se probaron hipótesis de causalidad. Los pedidos aceptados están censurados por capacidad y preceden a cancelaciones.

En demanda latente, el MAE medio por categoría pasó de 8,75 a 6,52 unidades semanales en 137 y de 9,37 a 6,45 en 293. Mejoras de 25,5 % y 31,1 %, respectivamente. En pedidos aceptados las mejoras fueron 8,3 % y 13,4 % con capacidad base, y 5,4 % y 9,6 % con capacidad reducida. Se supera el criterio de mejora para la demostración sintética. MAE promedia errores absolutos, RMSE da más peso a extremos, WAPE divide la suma absoluta por las unidades observadas y el sesgo promedia pronóstico menos observado. Los intervalos usan el percentil 90 del error absoluto de desarrollo. Su cobertura se mide fuera de muestra y no implica garantía.

## Clientes

Se compararon K-means, Ward y DBSCAN con alternativas de escalado, transformaciones, exclusión de promoción y recorte de extremos. El candidato elegido en desarrollo fue K-means robusto con tres grupos y recorte por percentiles 1 y 99. K-means minimiza la distancia cuadrática intragrupo. Silhouette contrasta dispersión interna y proximidad al vecino, Davies–Bouldin compara dispersión relativa entre grupos y ARI corrige el acuerdo de particiones esperado por azar.

El ARI temporal fue 0,160 y 0,159 con capacidad base y 0,151 y 0,129 con capacidad reducida. Ninguno alcanza 0,60. La separación transversal no demuestra persistencia. Los tamaños, medianas RFM y promoción, y cargas PCA se conservan de forma agregada. Una prueba hipotética de comunicación por recencia o afinidad requeriría perfiles estables y una evaluación prospectiva con clientes reales. Dictamen favorable para exploración y desfavorable para segmentación persistente.

## Cancelación

La regresión logística fue elegida por average precision en validación, frente a prevalencia, regla por plazo prometido, bosque y boosting. Se entrenaron únicamente con información de creación y se descartó el seguimiento incompleto. El logit expresa la relación lineal entre predictores y log-odds de cancelación. Los coeficientes en la escala transformada y las importancias internas de árboles son descriptivos.

Con capacidad base, average precision de 0,081 y 0,087 y ROC-AUC de 0,582 y 0,591. Brier de 0,05954 y 0,05949. A costo 4:1, tanto logística como prevalencia emitieron cero alertas y omitieron 574 y 549 cancelaciones. F1 y recall fueron cero. La precisión se registra como cero por convención cuando no hay alertas. La sensibilidad de costos 2:1 y 10:1, las matrices y las bandas de calibración constan en evaluation.json. El Brier es el promedio del error cuadrático probabilístico. Los cuatro escenarios ilustran sensibilidad, no constituyen intervalos de confianza. Dictamen desfavorable para utilidad de alertas a 4:1.

## Reproducción y alcance

Ejecutar desde la raíz con Python 3.13 y las dependencias fijadas en tools/ds/requirements.txt.

```powershell
py -3.13 -B tools/ds_v2/run.py --output data/aurelia/ds/nueva-v2
py -3.13 -B tools/ds_v2/test_v2.py
```

Cinco pruebas específicas aprobadas. El notebook abre la corrida privada sin reentrenar ni alterar selecciones. Los JSON contienen diagnósticos, selección, perfiles, métricas y los cuatro pronósticos por serie. Se preservaron DE, EDA, Power BI, V16 y DS v1. La validación comercial requeriría datos observados con trazabilidad, disponibilidad real, seguimiento de cancelaciones y evaluación prospectiva de decisiones.
