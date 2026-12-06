# Validación / Validation

Versión 1.3 (establecimientos RENIPRESS al 30/11/2026). *English summary at the end.*

Este mapa es un modelo. Esta página reúne todo lo que se ha comprobado sobre sus resultados, y lo que todavía no, para que cada usuario decida cuánto confiar en él.

## Resumen

| Comprobación | Resultado |
|---|---|
| Calibración con 12 viajes entre ciudades | Error típico ~9 %; el modelo queda en promedio 2 % por encima |
| Comparación con Carrasco-Escobar y col. (2020) | Mismo orden de magnitud; este mapa da tiempos más altos a postas (56 vs 39 min) y similares a hospitales (174 vs 152 min) |
| Sensibilidad al factor de pendiente (K = 1 a 3) | Personas a más de 1 h de una posta: 1.9 a 2.2 millones (5.7 a 6.5 %) |
| Cálculo por celda de población en vez de por centro poblado | 7.0 % a más de 1 h (frente a 6.1 %) |
| Centros poblados con confianza baja | 6,704 de 134,854 (unas 185,000 personas) |
| Comparación con viajes reales en zonas rurales (a pie o en bote) | **Pendiente**: no hay datos abiertos de este tipo |
| Comparación con el mapa mundial del Malaria Atlas Project (Weiss y col., 2020) | **Pendiente** |

## 1. Calibración con viajes entre ciudades

La velocidad en vehículo se divide entre (1 + K × pendiente). K = 2 se eligió comparando el modelo con el tiempo típico de 12 viajes por carretera (tiempos de planificadores de rutas). Error cuadrático medio del logaritmo: 0.088 (~9 %).

| Viaje | Modelo (h) | Típico (h) |
|---|---|---|
| Lima – Huancayo | 6.7 | 6.5 |
| Lima – Trujillo | 7.6 | 8.5 |
| Cusco – Puno | 7.1 | 6.5 |
| Cusco – Puerto Maldonado | 9.4 | 9.0 |
| Arequipa – Puno | 5.3 | 5.0 |
| Lima – Huaraz | 7.0 | 7.5 |
| Chiclayo – Chachapoyas | 10.1 | 8.5 |
| Cajamarca – Trujillo | 5.4 | 6.0 |
| Huancayo – Huancavelica | 3.1 | 3.0 |
| Cusco – Abancay | 5.0 | 4.5 |
| Ayacucho – Lima | 10.3 | 9.5 |
| Tarapoto – Yurimaguas | 2.4 | 2.5 |

**Límite:** son viajes largos por carreteras principales. No validan los tramos que más pesan en los resultados rurales: caminar por senderos y viajar en bote.

## 2. Comparación con Carrasco-Escobar y col. (2020)

[Carrasco-Escobar y col. (2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7524891/) calcularon el tiempo desde 145,134 localidades hasta establecimientos del MINSA y gobiernos regionales, con una superficie de fricción de 30 m en Google Earth Engine.

| Medida (minutos, mediana y rango intercuartil) | Carrasco-Escobar 2020 | Este mapa v1.3 |
|---|---|---|
| Atención primaria, todas las localidades | 39 (20 a 93) | 56 (25 a 113) |
| Hospital (nivel secundario en el estudio; II o III aquí) | 152 (75 a 251) | 174 (86 a 278) |
| Atención primaria, zonas rurales | 85 | 60 |
| Atención primaria, zonas urbanas | 16 | 8 |
| Hospital, zonas rurales | 226 | 181 |
| Hospital, zonas urbanas | 70 | 39 |

En este mapa, "urbano" es una aproximación: centros poblados con 500 o más personas estimadas (6,937 lugares). El estudio usa la clasificación oficial, así que las filas urbano/rural no son directamente comparables.

**Por qué difieren:**

- **Lugares distintos:** el estudio usa localidades del Ministerio de Educación (2018); este mapa usa centros poblados del IGN (2025), con más caseríos y estancias pequeñas de altura.
- **Establecimientos de otro año:** el estudio usa RENAES 2017 (7,881 de atención primaria); este mapa usa RENIPRESS 2026 (8,785 postas públicas).
- **Caminos:** el estudio usa la red vial del MTC; este mapa usa OpenStreetMap, que tiene más caminos vecinales pero también vacíos.
- **Método:** el estudio usa una cuadrícula (se puede atravesar cualquier terreno a una velocidad según la cobertura del suelo); este mapa usa la red de caminos y ríos y solo camina fuera de ella al inicio y al final.

## 3. Sensibilidad al factor de pendiente

El factor K que reduce la velocidad en pendiente es el supuesto más influyente. Con K entre 1 y 3 (el valor calibrado es 2):

| K | Mediana por centro poblado a posta | Personas a más de 1 h de una posta | Personas a más de 2 h de un hospital |
|---|---|---|---|
| 1.0 | 54 min | 1.88 millones (5.7 %) | 4.38 millones (13.2 %) |
| **2.0 (usado)** | **56 min** | **2.03 millones (6.1 %)** | **4.87 millones (14.6 %)** |
| 3.0 | 59 min | 2.17 millones (6.5 %) | 5.25 millones (15.8 %) |

Las cifras nacionales cambian poco; el orden de las zonas más alejadas casi no cambia.

## 4. Revisiones internas (versión 1.3)

- **Islas de caminos:** OpenStreetMap tenía 13,149 piezas de caminos sin conexión con la red principal (mediana: 150 m de distancia). 7,733 centros poblados tomaban como camino más cercano una de esas piezas. Ahora cada isla se une a la red con un tramo a pie.
- **Velocidades imposibles:** los centros poblados a más de 3 km de su posta cuyo tiempo implica avanzar a menos de 1 km/h en línea recta bajaron de 2,116 a 1,589. Los que quedan están sobre todo en laderas empinadas sin senderos en el mapa; se marcan con confianza baja.
- **Vehículo más lento que a pie:** en 319 centros poblados (posta) y 92 (hospital) el tiempo en vehículo salía mayor que a pie. Ahora se usa el menor de los dos.
- **Confianza:** 98,409 alta, 29,741 media, 6,704 baja. De los 34,145 centros poblados habitados a más de 1 h de una posta, 2,648 tienen confianza baja.
- **Población en el lugar equivocado:** en la versión 1.2, los dos primeros lugares del ranking por centro poblado eran los anexos 21 y 24 de Jicamarca (Huarochirí), en el borde este de Lima, con ~73,000 personas a más de 2 h. Era población de la ciudad asignada a un punto de ladera sin caminos cercanos. Desde la versión 1.3 cada celda de población va al centro poblado cercano con un tiempo de viaje parecido al suyo (10,329 celdas, ~453,000 personas, cambiaron de lugar).
- **Ranking por centro poblado:** de los 60 primeros lugares, 21 tienen confianza baja y 36 media. Los lugares más alejados son justamente los que el modelo conoce peor, así que el ranking sirve para elegir dónde verificar, no como lista final.
- **Cálculo por celda:** si el tiempo se calcula para cada celda de población (~1 km) en vez de para cada centro poblado, el 7.0 % de la población queda a más de 1 h de una posta (6.5 a 7.4 % con K de 1 a 3), algo más que el 6.1 % del cálculo por centro poblado. Las dos cifras son estimaciones válidas; el mapa usa la segunda porque está ligada a lugares con nombre.

## 5. Lo que falta

- **Viajes reales en zonas rurales:** comparar con tiempos reportados por hogares o brigadas (por ejemplo, en encuestas nacionales) cuando haya datos abiertos por centro poblado.
- **Malaria Atlas Project:** comparar el tiempo en cada centro poblado con el mapa mundial de [Weiss y col. (2020)](https://www.nature.com/articles/s41591-020-1059-1) (cuadrícula de 1 km, datos de 2019).

---

## English summary

- **Calibration:** 12 intercity road trips, ~9 % typical error (table in section 1). This does not validate rural walking or boat legs, which drive most remote results.
- **Benchmark:** versus Carrasco-Escobar et al. (2020), median time to primary care is 56 vs 39 min and to hospital 174 vs 152 min. Differences come from a denser 2025 IGN village layer, 2026 facility registry, OSM roads vs the MTC network, and a network model vs a raster friction surface (section 2).
- **Sensitivity:** varying the slope factor K from 1 to 3 moves people >1 h from a public primary-care facility between 1.88 and 2.17 million (5.7 to 6.5 %). Computing times per ~1 km population cell instead of per village gives 7.0 %.
- **Internal checks (v1.3):** 13,149 disconnected OSM road fragments joined to the main network; villages with implied straight-line speed under 1 km/h reduced from 2,116 to 1,589; vehicle time capped at walking time; population cells now go to a nearby village with similar access (this removed Lima's eastern edge from the top of the remote-village ranking); per-village confidence flag (98,409 high, 29,741 medium, 6,704 low). 57 of the top 60 villages in the priority ranking have medium or low confidence, so the ranking is a list of places to verify.
- **Not yet done:** comparison with ground-truth rural trips and with the Malaria Atlas Project global travel-time map.
