# Validación / Validation

Versión 1.7 (establecimientos RENIPRESS al 30/11/2026). *English summary at the end.*

Este mapa es un modelo. Esta página reúne todo lo que se ha comprobado sobre sus resultados, y lo que todavía no, para que cada usuario decida cuánto confiar en él.

## Resumen

| Comprobación | Resultado |
|---|---|
| **32,929 respuestas de la encuesta de hogares del INEI** (sección 1a) | Mediana a la posta: 13 min en el modelo y 10 en la encuesta (5 min en la 1.6). Dentro de un factor de 2: 55 % a postas y 62 % a hospitales en 2024 (34 y 36 % en la 1.6) |
| **146 viajes reportados** por oficinas de salud y estudios (sección 1b) | Viajes en vehículo de 1 h o más: 95 % dentro de un factor de 1.5 (88 % en la 1.6). Viajes cortos y a pie: bastante peor |
| 12 viajes entre ciudades | Error típico ~7 % (9 % en la 1.4.1); el modelo queda en promedio 4 % por debajo |
| Comparación con Carrasco-Escobar y col. (2020) | Mismo orden de magnitud; este mapa da tiempos más altos a postas (52 vs 39 min) y a hospitales (170 vs 152 min); 9 minutos son de espera |
| Sensibilidad al factor de pendiente (K = 1 a 3) | Personas a más de 1 h de una posta: 1.59 a 1.93 millones (4.8 a 5.8 %) |
| Cálculo por celda de población en vez de por centro poblado | 7.5 % a más de 1 h (frente a 5.3 %) |
| Centros poblados con confianza baja | 3,736 de 134,854 (unas 111,000 personas) |
| Población de las 196 provincias contra el INEI (sección 3b) | Todas coinciden con la proyección 2022; las 27 con dato publicado del censo 2025 están dentro de 13 % |
| Hospitales de categoría "E", revisados uno por uno (sección 3c) | 9 de 22 públicos y 4 de 16 de EsSalud cuentan como hospital |
| Comparación con el mapa mundial del Malaria Atlas Project (Weiss y col., 2020) | **Pendiente** |

## 1. Calibración con viajes entre ciudades

La velocidad en vehículo se divide entre (1 + K × pendiente). K = 2 se eligió comparando el modelo con el tiempo típico de 12 viajes por carretera (tiempos de planificadores de rutas). Error cuadrático medio del logaritmo: 0.073 (~7 %) en la versión 1.5 (0.088 en la 1.4.1). Estos 12 viajes no se usaron para los ajustes de la versión 1.5.

| Viaje | Modelo (h) | Típico (h) |
|---|---|---|
| Lima – Huancayo | 5.9 | 6.5 |
| Lima – Trujillo | 7.5 | 8.5 |
| Cusco – Puno | 7.0 | 6.5 |
| Cusco – Puerto Maldonado | 9.1 | 9.0 |
| Arequipa – Puno | 5.1 | 5.0 |
| Lima – Huaraz | 6.8 | 7.5 |
| Chiclayo – Chachapoyas | 8.8 | 8.5 |
| Cajamarca – Trujillo | 5.4 | 6.0 |
| Huancayo – Huancavelica | 3.0 | 3.0 |
| Cusco – Abancay | 4.1 | 4.5 |
| Ayacucho – Lima | 9.5 | 9.5 |
| Tarapoto – Yurimaguas | 2.4 | 2.5 |

Los tiempos de esta tabla son solo de manejo: no incluyen los 9 minutos de la versión 1.7.

**Límite:** son viajes largos por carreteras principales. No validan los tramos rurales; para eso está la sección 1b.

## 1a. Encuesta de hogares del INEI (versión 1.7)

La ENAHO pregunta cada año a miles de hogares "Generalmente, ¿cuánto tiempo demora para llegar al establecimiento de salud donde acudió?". Se comparó cada respuesta con el tiempo del modelo desde el lugar de la encuesta hasta el establecimiento más cercano del tipo que la persona mencionó: 22,802 respuestas sobre postas y centros de salud y 10,127 sobre hospitales, de 2019 y 2024.

**Ajuste:** el modelo daba 3 a 7 minutos en viajes cortos donde la gente responde 10 a 15. Se probó sumar un tiempo fijo a los viajes en vehículo, usando solo 2019 y viajes de hasta 45 minutos: el mejor valor fue 9 minutos (entre 8 y 11 casi no hay diferencia). Las respuestas de 2024 no se usaron para elegirlo:

| Respuestas de 2024 | N.º | Mediana reportada | Mediana 1.6 | Mediana 1.7 | Dentro de ×2, 1.6 | Dentro de ×2, 1.7 |
|---|---|---|---|---|---|---|
| Posta o centro de salud, ciudad | 2,672 | 10 min | 4 | 11 | 24 % | 58 % |
| Posta o centro de salud, pueblo | 3,005 | 10 min | 4 | 9 | 33 % | 61 % |
| Posta o centro de salud, campo | 4,721 | 15 min | 12 | 21 | 40 % | 49 % |
| Hospital, ciudad | 2,887 | 15 min | 7 | 16 | 33 % | 67 % |
| Hospital, pueblo | 1,069 | 20 min | 17 | 26 | 40 % | 53 % |
| Hospital, campo | 427 | 30 min | 46 | 55 | 46 % | 56 % |

- **Cuánto se puede pedir:** personas del mismo lugar tampoco responden igual. En las postas, solo el 78 % de las respuestas está dentro de ×2 de la mediana de sus vecinos.
- **Porcentaje a más de 1 hora de su posta:** 4.2 % según la encuesta de 2024 y 4.1 % según el modelo en los mismos lugares.
- **Sesgo:** la encuesta solo incluye a quienes fueron a atenderse, y quien vive lejos va menos. Por eso los tiempos a hospital del modelo salen más altos en pueblos y campo.
- **Años descartados:** en 2017, 2018, 2022 y 2023 las coordenadas publicadas no guardan relación con los tiempos en el campo, así que no se usaron.
- **Postas mal ubicadas:** la encuesta mostró pueblos donde la gente tarda 5 minutos y el registro pone la posta a 10 o 30 km. Se corrigieron 20 casos, solo cuando hay al menos dos hogares y otra fuente que coincide.
- **Resultado por grupo y código:** [`datos/descargas/validacion_encuesta_inei.csv`](datos/descargas/validacion_encuesta_inei.csv) y `scripts/valida_encuesta.py`. No se publican respuestas de hogares.

## 1b. Viajes reportados por oficinas de salud y estudios (versión 1.5)

Se reunieron 158 viajes publicados, casi todos entre un pueblo o posta y otro establecimiento o la capital del distrito. 146 se pudieron ubicar con claridad en los dos extremos. La lista con fuentes y enlaces está en [`entradas/viajes_reportados.csv`](entradas/viajes_reportados.csv) y el resultado viaje por viaje en [`datos/descargas/viajes_validacion.csv`](datos/descargas/viajes_validacion.csv).

"Razón" es el tiempo del modelo dividido entre el reportado (1.00 = igual; menos de 1 = el modelo es más rápido). "Error típico" es la mediana del error, como factor.

| Viajes | N.º | Razón 1.4.1 | Razón 1.5 | Error típico 1.4.1 | Error típico 1.5 | Dentro de ×1.5, 1.4.1 | Dentro de ×1.5, 1.5 |
|---|---|---|---|---|---|---|---|
| Vehículo, 1 h o más | 57 | 0.86 | 0.92 | ×1.26 | ×1.24 | 81 % | 88 % |
| Vehículo, menos de 1 h | 42 | 0.77 | 0.88 | ×1.73 | ×1.66 | 36 % | 40 % |
| A pie | 26 | 1.65 | 1.56 | ×1.65 | ×1.56 | 38 % | 50 % |
| Bote común | 18 | 1.32 | 1.37 | ×1.32 | ×1.37 | 61 % | 83 % |
| Lancha rápida | 3 | 2.66 | 2.08 | ×2.66 | ×2.08 | 0 % | 0 % |

**Con los 9 minutos de la versión 1.7** (estos viajes no se usaron para elegirlos):

| Viajes en vehículo | N.º | Razón 1.6 | Razón 1.7 | Dentro de ×1.5, 1.6 | Dentro de ×1.5, 1.7 |
|---|---|---|---|---|---|
| 1 h o más | 57 | 0.92 | 1.00 | 88 % | 95 % |
| 30 a 59 min | 27 | 0.69 | 0.99 | 33 % | 63 % |
| Menos de 30 min | 15 | 1.09 | 1.70 | 53 % | 33 % |

Los viajes de menos de 30 minutos empeoran: parecen tiempos de manejo de un vehículo de salud, sin espera. En bote, de 17 viajes con ruta, los que quedan dentro de ×1.5 pasan de 88 a 82 %. A pie no cambia.

**Dónde falla el modelo:**

- **Viajes cortos en vehículo:** calcula menos tiempo que el reportado (por ejemplo, La Querencia – Huaral: 10 min contra 30). Hasta la versión 1.6 el modelo no incluía esperas. Sigue sin incluir paradas ni tráfico.
- **A pie:** calcula más tiempo que el reportado. Faltan senderos y atajos en el mapa. Varios documentos parecen usar una regla fija (10 min por km), así que el dato reportado tampoco es una medición exacta.
- **Lancha rápida:** el modelo solo tiene botes comunes, y los viajes en lancha rápida toman la mitad o menos.
- **Caminos que aún faltan:** Yaurin – Conchamarca sale en 165 min contra 30 reportados, por un rodeo de más de 20 km. Huaysi – Nuevo Valentín no tiene ruta en el modelo.

**Ajustes hechos con estos viajes:** los caminos sin asfaltar, y los menores sin dato de superficie, usan ahora el 75 % de la velocidad anterior, y los botes van a 16 y 8 km/h (antes 12 y 6). El ajuste de caminos se probó dejando fuera una fuente cada vez: en los viajes de 1 h o más, los que quedan dentro de ×1.5 subieron de 69 a 82 % en las fuentes no usadas para ajustar. El ajuste de botes no tiene una prueba independiente.

**Límite de los datos:** la mitad de los viajes en vehículo son de una sola red (Huaral). Son tiempos declarados en documentos de 2014 a 2026, no mediciones con GPS.

## 1c. Efecto de cada cambio de la versión 1.5

- **Unión de cada pueblo con el camino:** hasta la 1.4.1 se caminaba hasta el cruce más cercano, aunque el camino pasara al lado. Afectaba a 51,503 centros poblados (más de 300 m de diferencia). Es el cambio que más pesa.
- **Caminos agregados (~14,400 km):** 1,117 centros poblados (unas 35,000 personas) quedan más de 15 min más cerca de una posta. En el total nacional casi no se nota. En una revisión a ojo de 16 grupos de caminos en imágenes Sentinel-2, los de 1 km o más coincidían con algo visible en la imagen (caminos, calles o caminos agrícolas) y algunos de los más cortos eran dudosos; por eso se descartan los grupos de menos de 500 m. Aún puede haber falsos caminos.
- **Ubicación de establecimientos:** la regla anterior movía establecimientos que estaban bien ubicados. 44 volvieron a su coordenada del registro (varios en Lurigancho y Jicamarca, al este de Lima). Al probar el método con 2,500 establecimientos de ubicación conocida, el error mediano fue de 0.03 km usando otros mapas, 0.4 km por nombre del centro poblado y 4 km por capital de distrito.

## 2. Comparación con Carrasco-Escobar y col. (2020)

[Carrasco-Escobar y col. (2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7524891/) calcularon el tiempo desde 145,134 localidades hasta establecimientos del MINSA y gobiernos regionales, con una superficie de fricción de 30 m en Google Earth Engine.

| Medida (minutos, mediana y rango intercuartil) | Carrasco-Escobar 2020 | Este mapa v1.7 |
|---|---|---|
| Atención primaria, todas las localidades | 39 (20 a 93) | 52 (28 a 99) |
| Hospital (nivel secundario en el estudio; II o III aquí) | 152 (75 a 251) | 170 (86 a 276) |
| Atención primaria, zonas rurales | 85 | 55 |
| Atención primaria, zonas urbanas | 16 | 16 |
| Hospital, zonas rurales | 226 | 177 |
| Hospital, zonas urbanas | 70 | 43 |

En este mapa, "urbano" es una aproximación: centros poblados con 500 o más personas estimadas (6,666 lugares). El estudio usa la clasificación oficial, así que las filas urbano/rural no son directamente comparables.

**Por qué difieren:**

- **Lugares distintos:** el estudio usa localidades del Ministerio de Educación (2018); este mapa usa centros poblados del IGN (2025), con más caseríos y estancias pequeñas de altura.
- **Establecimientos de otro año:** el estudio usa RENAES 2017 (7,881 de atención primaria); este mapa usa RENIPRESS 2026 (8,789 postas públicas).
- **Caminos:** el estudio usa la red vial del MTC; este mapa usa OpenStreetMap, que tiene más caminos vecinales pero también vacíos.
- **Método:** el estudio usa una cuadrícula (se puede atravesar cualquier terreno a una velocidad según la cobertura del suelo); este mapa usa la red de caminos y ríos y solo camina fuera de ella al inicio y al final.

## 3. Sensibilidad al factor de pendiente

El factor K que reduce la velocidad en pendiente es el supuesto más influyente. Con K entre 1 y 3 (el valor calibrado es 2):

| K | Mediana por centro poblado a posta | Personas a más de 1 h de una posta | Personas a más de 2 h de un hospital |
|---|---|---|---|
| 1.0 | 48 min | 1.59 millones (4.8 %) | 4.01 millones (12.0 %) |
| **2.0 (usado)** | **52 min** | **1.77 millones (5.3 %)** | **4.41 millones (13.2 %)** |
| 3.0 | 55 min | 1.93 millones (5.8 %) | 4.74 millones (14.2 %) |

Las cifras nacionales cambian poco; el orden de las zonas más alejadas casi no cambia.

## 3b. Población por provincia (versión 1.6)

- La versión 1.5.1 daba al Callao 257,919 personas porque Overture Maps no tiene población para esa provincia. En otras 10 provincias la cifra de Overture se aleja más de un tercio de la del INEI (Barranca, Cajatambo, Canta, Caylloma, Condorcanqui, Datem del Marañón, Huaral, Huarochirí, Huaura y Vilcas Huamán). Ya no se usa.
- **Control automático:** el proceso se detiene si falta una provincia, si la tabla no suma los totales nacionales del INEI (31,237,385 en 2017 y 33,396,698 en 2022), si alguna provincia se aleja más de 20 % del censo 2025 o si el mapa terminado difiere más de 2 % en alguna provincia. Se probó poniendo a propósito el error del Callao: el proceso se detuvo.
- **Contra el censo 2025:** el INEI ha publicado por ahora la población contada de las 27 provincias con más de 200,000 habitantes. Sumando la omisión nacional (4.25 %), la proyección 2022 queda entre 0.88 (Lambayeque) y 1.13 (San Román) veces ese censo; Callao, 1.08. Cuando salga la tabla completa convendrá usarla.
- **Límite:** dentro de cada provincia, el reparto entre pueblos sigue siendo una estimación de HRSL.

## 3c. Hospitales de categoría "E" (versión 1.6)

Una revisión independiente encontró que Juanjuí figuraba a 140 minutos de un hospital teniendo uno. Al revisar los 22 establecimientos públicos II-E y III-E apareció otro caso más grande: los dos hospitales públicos de Huancayo son III-E, y la ciudad figuraba a 47 minutos de un hospital. La regla está en el README (método, punto 1) y cada decisión, con fuentes, en [`entradas/HOSPITALES_E.csv`](entradas/HOSPITALES_E.csv).

- **Cambio:** unas 240,000 personas quedan más de 1 hora más cerca de un hospital (provincias de Mariscal Cáceres, Bellavista, Islay, La Mar y Huallaga). Ningún centro poblado queda más lejos.
- **Casos con servicio limitado:** Alto Inclán (Mollendo) programa cirugías solo dos días por semana, y Pacasmayo tenía en 2024 especialistas 12 horas al día. Cuentan como hospital, pero una emergencia quirúrgica puede terminar en otro.
- **Casos por confirmar:** en Chalhuanca, Banda de Shilcayo, Simón Bolívar (Cajamarca), Municipal de Arequipa y Jesús Nazareno (Ayacucho) no se encontró una fuente que confirme cirugías. Solo Chalhuanca cambiaría los tiempos de forma importante.
- **EsSalud (versión 1.7):** de 16 revisados, cuentan como hospital Huaraz, Chimbote, Huariaca y Virgen de la Puerta. En Sullana, Ferreñafe, Naylamp, Florencia de Mora y la Clínica Universitaria de Puno faltó confirmar la cirugía o la emergencia, y cuentan como centro de salud.
- **Actividad de los demás hospitales:** entre los públicos de nivel II y III que no son "E", solo cuatro no reportan emergencias a SUSALUD entre 2024 y marzo de 2026: Atalaya, Llata y Especialidades de Sullana, que según noticias publicadas funcionan, y el antiguo Hospital Vitarte, reemplazado por el de Lima Este, a menos de 1 km.
- **Fuentes:** noticias, informes públicos y actividad que cada establecimiento declara a SUSALUD. Dos cifras declaradas de emergencias (San Miguel y Chalhuanca) no son creíbles y no se usaron.

## 4. Revisiones internas (versiones 1.3 a 1.4.1)

*Las cifras de esta sección son de esas versiones. En la 1.5, los centros poblados con velocidad implícita menor de 1 km/h bajan a 1,010 y la confianza queda en 108,164 alta, 22,932 media y 3,758 baja.*

- **Islas de caminos:** OpenStreetMap tenía 13,149 piezas de caminos sin conexión con la red principal (mediana: 150 m de distancia). 7,733 centros poblados tomaban como camino más cercano una de esas piezas. Ahora cada isla se une a la red con un tramo a pie.
- **Velocidades imposibles:** los centros poblados a más de 3 km de su posta cuyo tiempo implica avanzar a menos de 1 km/h en línea recta bajaron de 2,116 a 1,589. Los que quedan están sobre todo en laderas empinadas sin senderos en el mapa; se marcan con confianza baja.
- **Vehículo más lento que a pie:** en 319 centros poblados (posta) y 92 (hospital) el tiempo en vehículo salía mayor que a pie. Ahora se usa el menor de los dos.
- **Confianza:** 98,409 alta, 29,741 media, 6,704 baja. De los 34,103 centros poblados habitados a más de 1 h de una posta, 2,632 tienen confianza baja.
- **Población en el lugar equivocado:** en la versión 1.2, los dos primeros lugares del ranking por centro poblado eran los anexos 21 y 24 de Jicamarca (Huarochirí), en el borde este de Lima, con ~73,000 personas a más de 2 h. Era población de la ciudad asignada a un punto de ladera sin caminos cercanos. Desde la versión 1.3 cada celda de población va al centro poblado cercano con un tiempo de viaje parecido al suyo (10,329 celdas, ~453,000 personas, cambiaron de lugar).
- **Población de ciudades fuera de lugar (versión 1.4.1):** en la versión 1.4, Amelia (Yavarí, frontera con Brasil) figuraba con ~17,700 personas y era segunda en el ranking. Era la población de Atalaia do Norte, en la orilla brasileña: la capa HRSL es mundial y el recorte por país se hacía en celdas de ~1 km. Ahora se recorta en la resolución original (~30 m), así que no se cuentan pueblos del otro lado de la frontera (también Benjamin Constant y Tabatinga/Leticia). Además, un bloque de celdas muy densas al oeste y al norte de Iquitos (un error conocido de HRSL, ~488,000 personas) se pasaba a la capital de distrito más cercana, y Santa María del Alto Nanay llegaba a ~49,000 personas; ahora se pasa a la ciudad más cercana (categoría CIUDAD del IGN), es decir, Iquitos y Punchana.
- **Ranking por centro poblado:** de los 60 primeros lugares, 23 tienen confianza baja y 34 media. Los lugares más alejados son justamente los que el modelo conoce peor, así que el ranking sirve para elegir dónde verificar, no como lista final.
- **Cálculo por celda:** si el tiempo se calcula para cada celda de población (~1 km) en vez de para cada centro poblado, el 6.8 % de la población queda a más de 1 h de una posta (6.3 a 7.2 % con K de 1 a 3), algo más que el 6.0 % del cálculo por centro poblado. Las dos cifras son estimaciones válidas; el mapa usa la segunda porque está ligada a lugares con nombre.

## 5. Lo que falta

- **Más viajes medidos:** los tiempos de la sección 1b son declarados. Harían falta recorridos con GPS, sobre todo a pie, en lancha rápida y en más regiones.
- **Malaria Atlas Project:** comparar el tiempo en cada centro poblado con el mapa mundial de [Weiss y col. (2020)](https://www.nature.com/articles/s41591-020-1059-1) (cuadrícula de 1 km, datos de 2019).

---

## English summary

- **INEI household survey (v1.7):** 32,929 answers from 2019 and 2024 on how long people take to reach their clinic or hospital (section 1a). Nine minutes per vehicle trip, fitted to 2019 only, raise the 2024 answers within a factor of 2 from 34 to 55 % for clinics and from 36 to 62 % for hospitals; people in the same place agree with each other 78 % of the time. Among the 146 reported trips, vehicle trips of 1 h or more within a factor of 1.5 rise from 88 to 95 %, but those under 30 min get worse (53 to 33 %). The survey also exposed 20 misplaced rural clinics, now corrected. It only covers people who sought care, so it under-represents those far away.
- **Reported trips (v1.5):** 146 trips published by health offices and studies (section 1b). Vehicle trips of 1 h or more: 88 % within a factor of 1.5 (81 % in v1.4.1). The model does poorly on short vehicle trips (40 % within ×1.5, it leaves out waiting and stops), walking (50 %, it is too slow) and speedboats (none of 3). These are stated times, not GPS measurements, and half of the vehicle trips come from one health network.
- **Intercity trips:** 12 trips, ~7 % typical error (not used for the v1.5 adjustments).
- **What changed the results:** villages now join the nearest point of a road rather than the nearest junction (51,503 places affected). Added roads (~14,400 km) bring 1,117 places more than 15 min closer but barely move national figures.
- **Benchmark:** versus Carrasco-Escobar et al. (2020), median time to primary care is 52 vs 39 min and to hospital 170 vs 152 min (v1.7, including 9 minutes of waiting). Differences come from a denser 2025 IGN village layer, 2026 facility registry, OSM roads vs the MTC network, and a network model vs a raster friction surface (section 2).
- **Sensitivity:** varying the slope factor K from 1 to 3 moves people >1 h from a public primary-care facility between 1.59 and 1.93 million (4.8 to 5.8 %). Computing times per ~1 km population cell instead of per village gives 7.5 % (5.3 % per village).
- **Population check (v1.6):** all 196 provinces match INEI's 2022 projection, and the 27 provinces with published 2025 census counts are within 13 % of them. The build stops if a province is missing or off.
- **"E"-category hospitals (v1.6):** all 22 public ones were reviewed; 9 count as hospitals. Two of them have limited surgery hours (Mollendo, Pacasmayo), and Chalhuanca is still to be confirmed.
- **EsSalud hospitals (v1.7):** 16 reviewed with the same rule; Huaraz, Chimbote, Huariaca and Virgen de la Puerta count as hospitals.
- **Population fix (v1.4.1):** HRSL is now clipped to Peru at its native ~30 m resolution, so Brazilian and Colombian border towns (Atalaia do Norte, Benjamin Constant, Tabatinga/Leticia) are no longer counted in Peruvian villages such as Amelia (was ~17,700 people). A known HRSL artifact west and north of Iquitos (~488,000 people) is now reassigned to the nearest city instead of the nearest district capital.
- **Internal checks (v1.3):** 13,149 disconnected OSM road fragments joined to the main network; villages with implied straight-line speed under 1 km/h reduced from 2,116 to 1,589; vehicle time capped at walking time; population cells now go to a nearby village with similar access (this removed Lima's eastern edge from the top of the remote-village ranking); per-village confidence flag (98,409 high, 29,741 medium, 6,704 low). 57 of the top 60 villages in the priority ranking have medium or low confidence, so the ranking is a list of places to verify.
- **Not yet done:** GPS-measured rural trips, and comparison with the Malaria Atlas Project global travel-time map.
