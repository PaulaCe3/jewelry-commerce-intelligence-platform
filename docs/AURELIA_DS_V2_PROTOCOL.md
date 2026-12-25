# Aurelia DS v2 | Protocolo previo a resultados

Se congela la simulación v1. Las semillas 42 y 73 son desarrollo. Las semillas 137 y 293 quedan reservadas para evaluación. Cada semilla de evaluación se ejecuta con capacidad 1,0 y 0,7. Los escenarios de capacidad son comparaciones pareadas de la misma demanda latente y no representan réplicas independientes. Dos semillas permiten una comprobación de sensibilidad, con alcance limitado para inferencia.

## Demanda

¿Qué método estima mejor las unidades de las próximas cuatro semanas? Hipótesis: modelar nivel y estacionalidad puede mejorar los baselines. Evaluar demanda latente y pedidos aceptados como series distintas, por categoría semanal. Los pedidos aceptados son previos a cancelaciones. Mantener los SKU intermitentes en el diagnóstico sin prometer pronóstico a ese grano. Incluir semanas completas y ceros. Variables candidatas: serie histórica y calendario conocido al emitir el pronóstico. Excluir promociones y capacidad futuras no anunciadas.

Usar expansión desde 104 semanas, orígenes cada cuatro semanas. Seleccionar por MAE agregado en desarrollo, semanas 105–156. Calibrar intervalos con errores de desarrollo y evaluar en semanas 157–208 de las semillas reservadas. Baselines ingenuo, estacional y media de ocho semanas. Candidatos: nivel exponencial y regresión armónica regularizada con tendencia. Evaluar RMSE, WAPE con denominador positivo, sesgo, cobertura y ancho. Exigir un 5 % de mejora de MAE frente al mejor baseline en ambos holdouts base para sostener superioridad. Diagnosticar tendencia, ACF y residuales. No interpretar capacidad como inventario. Los intervalos empíricos requieren estabilidad de los errores entre períodos.

## Clientes

¿Se recuperan perfiles de actividad y promoción que se mantengan en el tiempo? Dos ventanas consecutivas de 365 días con seguimiento completo para excluir cancelaciones. RFM y proporción promocional, compradores elegibles por ventana. Comparar escalado estándar y robusto, logaritmos, recorte de extremos y exclusión de promoción como sensibilidad. K-means y Ward para 2–5 grupos. DBSCAN como contraste exploratorio con ruido excluido al calcular separación y cobertura reportada por separado. PCA para interpretación. Comparar separación, Davies–Bouldin y ARI en submuestras. Comparar ARI temporal en compradores comunes, con perfiles medianos por ventana. Seleccionar en desarrollo por silhouette entre soluciones con ARI de remuestreo al menos 0,70 y cobertura al menos 90 %. Exigir ARI temporal de 0,60 para sostener persistencia. No equiparar segmentos con valor comercial.

## Cancelación

¿Mejora una regla basada en el riesgo la priorización de revisiones? Positivo si el pedido se cancela dentro de siete días desde su creación. Excluir filas sin seguimiento completo y purgar siete días en cada corte. Usar exclusivamente importe, promoción, canal y plazo prometido conocidos al crear. Comparar prevalencia, regla por plazo, logística, Random Forest y Gradient Boosting con configuraciones acotadas. Entrenar con semanas 1–125, elegir modelo y umbral en semanas 126–165 y evaluar en 166–208. Elegir modelo por average precision en desarrollo. Fijar umbrales de costo por razones FN:FP de 2, 4 y 10 exclusivamente en validación. Evaluar PR-AUC mediante average precision, ROC-AUC, Brier, bandas de calibración, precisión, recall, F1 y matriz de confusión. Comparar sensibilidad y costo incremental frente a prevalencia. Exigir reducción del costo a razón 4 en ambos holdouts base para sostener utilidad simulada. Una revisión no equivale a prevenir una cancelación.

## Diagnóstico y comunicación

Reportar distribuciones, dispersión, extremos, faltantes, dependencias y prevalencia cuando resulten pertinentes. Separar los resultados descriptivos del generador de cualquier interpretación comercial. Reportar todos los escenarios y resultados negativos. No usar resultados reservados para revisar el diseño.
