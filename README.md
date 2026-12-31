# Acceso a salud en Perú

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24947269.svg)](https://doi.org/10.5281/zenodo.24947269)

**Mapa:** https://open-good-works.github.io/acceso-salud-peru/

Tiempo de viaje estimado desde cada uno de los ~135,000 centros poblados del Perú hasta la **posta**, el **centro de salud**, el **hospital** y el **hospital de alta complejidad** más cercanos (públicos, o públicos + EsSalud), en vehículo o bote y a pie, con la población estimada de cada lugar. La página está en español e inglés.

*English summary below ([jump](#english)).*

## Para quién es

| Quién | Qué puede hacer |
|---|---|
| Planificadores de salud (DIRESA, redes, municipios) | Filtrar por departamento, provincia o distrito; ver un ranking de las zonas con más personas lejos de atención; descargar la tabla en CSV. |
| ONG y brigadas | Pestaña **Ranking → Por centro poblado**: lista de lugares habitados ordenados por prioridad (personas × tiempo de más), para ubicar campañas o servicios móviles. |
| Investigadores | Descargas completas (CSV, GeoJSON), diccionario de datos, código y método reproducible (`scripts/`). |
| Estudiantes y público | "Cómo leer este mapa" en la página, en lenguaje simple. |

## Resultados principales (versión 1.7, datos de establecimientos al 30/11/2026)

- **5.3 %** de la población (~1.8 millones de personas) vive a más de **1 hora** de una posta pública, en vehículo o bote.
- **13.2 %** (~4.4 millones) vive a más de **2 horas** de un hospital público (categoría II o III).
- **5.2 %** (~1.7 millones) vive a más de **2 horas** de un centro de salud público (I-3 o más).
- **32.3 %** (~10.8 millones) vive a más de **4 horas** de un hospital público de alta complejidad (III-1 o III-2).
- Sumar **EsSalud** cambia poco: 5.3 % sigue a más de 1 hora de una posta, 13.0 % a más de 2 horas de un hospital y 32.2 % a más de 4 horas de uno de alta complejidad, porque casi todos sus establecimientos están en ciudades que ya tienen uno público.
- Por centro poblado, la mediana es 52 minutos a una posta y 2 h 50 min a un hospital público; como la mayoría de la población vive en ciudades, la mediana por persona es de 12 y 20 minutos.

**Qué cambió en la versión 1.7** (son correcciones del cálculo; el acceso real no empeoró):

- **Los viajes en vehículo suman 9 minutos** por salir de casa y esperar o conseguir movilidad. Antes el mapa daba 3 o 4 minutos en ciudades y pueblos donde la gente dice tardar 10. El valor sale de la encuesta de hogares del INEI (ENAHO 2019) y se comprobó con las respuestas de 2024, que no se usaron para ajustarlo. Por eso suben un poco todas las cifras de arriba. Ver [VALIDACION.md](VALIDACION.md), sección 1a.
- **20 postas rurales mal ubicadas en el registro** (entre 2 y 37 km) pasan a la ubicación de su pueblo, según la encuesta y el mapa de centros poblados ([`entradas/UBICACIONES_CORREGIDAS.csv`](entradas/UBICACIONES_CORREGIDAS.csv)).
- **Hospitales de EsSalud revisados.** Cuentan Huaraz, Chimbote, Huariaca y Virgen de la Puerta (Trujillo), que faltaban en la red "públicos + EsSalud".

**Qué cambió en la versión 1.6** (son correcciones del cálculo, no mejoras reales del acceso):

- **Hospitales que faltaban.** Nueve hospitales públicos registrados en una categoría "E" (especializada) no contaban, aunque atienden a toda la población y operan: Juanjuí, Bellavista (San Martín), San Miguel (La Mar), Alto Inclán de Mollendo, Pacasmayo, Túpac Amaru (Cusco), Daniel Alcides Carrión (Huancayo), Lima Este - Vitarte y Casimiro Ulloa (Lima). Juanjuí figuraba a 140 minutos de un hospital teniendo uno. Unas 240,000 personas quedan más de 1 hora más cerca de un hospital que en la 1.5.1. La regla está en el punto 1 del método y la lista completa, con fuentes, en [`entradas/HOSPITALES_E.csv`](entradas/HOSPITALES_E.csv).
- **Población.** Las 196 provincias usan ahora la proyección oficial del INEI para 2022 (33.4 millones). Antes venían de Overture Maps, que no tenía dato para el Callao (el mapa mostraba 257,919 personas en vez de 1,171,648) y daba cerca de 60 % de más en Caylloma y Condorcanqui. El proceso se detiene si el total de alguna provincia no coincide con el del INEI.

**Qué cambió en la versión 1.5.1:** se corrigió la población de las nueve provincias de la región Lima (Barranca, Cajatambo, Canta, Cañete, Huaral, Huarochirí, Huaura, Oyón y Yauyos), que venía equivocada en la fuente (por ejemplo, Canta figuraba con 270,011 personas). Ahora se usa el censo de 2017. Los tiempos de viaje no cambian; el total a más de 1 hora de una posta pasa de 4.6 % a 4.5 %.

**Qué cambió en la versión 1.5:** la 1.4.1 daba 6.0 % a más de 1 hora de una posta. La diferencia no es una mejora real del acceso, sino un cálculo más preciso: cada pueblo se une ahora al punto más cercano del camino (antes, al siguiente cruce), se agregaron caminos que faltaban, se revisaron las ubicaciones de los establecimientos y se ajustaron velocidades con viajes reportados. Ver [VALIDACION.md](VALIDACION.md).

## Método

1. **Establecimientos** (RENIPRESS, SUSALUD): solo estado ACTIVO.
   - Cuatro **niveles** (categorías del Ministerio de Salud; cada nivel incluye los superiores): *posta* = I-1 en adelante; *centro de salud* = I-3 en adelante; *hospital* = II-1, II-2, III-1 y III-2; *alta complejidad* = III-1 y III-2. Solo establecimientos generales (con o sin internamiento); no cuentan los institutos especializados (nombre que empieza con "Instituto"), aunque estén registrados como III-2 (desde la versión 1.4).
   - **Categorías "E"** (II-E, III-E; versión 1.6): la norma de categorías (NTS 021-MINSA) no obliga a un II-E a tener emergencia ni centro quirúrgico, así que la categoría sola no dice si funciona como hospital. Los 22 públicos se revisaron uno por uno. Cuenta como hospital el que cumple las tres condiciones: (a) atiende a toda la población, no a un solo grupo o especialidad; (b) tiene emergencia y hospitalización en uso; (c) una fuente publicada confirma que opera. Si cumple (a) pero no se pudo confirmar (c), cuenta como centro de salud (6 casos, entre ellos Lamas, sin sala de operaciones, y Chalhuanca). Los materno infantiles, pediátricos, de salud mental y de rehabilitación no cuentan (7). La decisión, el motivo, la actividad de 12 meses (setiembre de 2025 a agosto de 2026, reportada a SUSALUD y leída en datacloud.pe) y las fuentes están en [`entradas/HOSPITALES_E.csv`](entradas/HOSPITALES_E.csv). Un hospital "E" nuevo no cuenta hasta que se revise, y el proceso lo avisa. Desde la versión 1.7 la lista incluye 16 hospitales de EsSalud (categoría "E", o sin categoría en el registro) revisados con la misma regla: 4 cuentan como hospital, 5 como centro de salud y 7 no cuentan.
   - **Hospitales nuevos o cerrados:** se sigue el registro. El Hospital de Frontera de San Ignacio (Cajamarca) está construido, pero al 30/11/2026 el registro mantiene a San Ignacio como centro de salud I-4 y no se encontró ninguna noticia de su apertura, así que no cuenta. El de Ferreñafe fue cerrado por SUSALUD en marzo de 2025 y tampoco cuenta.
   - Dos **redes**: *pública* = MINSA, gobiernos regionales y municipalidades, que atienden a toda la población (incluido el SIS); *pública + EsSalud* suma el Seguro Social, que atiende solo a sus asegurados. Sanidades de FF.AA. y policía, INPE y privados se muestran en el mapa pero no se usan como destino.
   - **Ubicación** (versión 1.5, `scripts/locate.py`): se usa la coordenada del registro si cae en su propio distrito (o a menos de 2 km de él), o si hay un centro poblado o establecimiento con el mismo nombre a menos de 3 km. Si no, se busca en otro registro del mismo establecimiento o en Overture Maps (41 establecimientos), en el centro poblado del mismo nombre (154) o, en último caso, en la capital del distrito (121). Otros 51 quedan donde dice el registro, marcados como dudosos. 11 no se pudieron ubicar. Se marcan en los datos (`ubicacion`). Desde la versión 1.7 se corrigen además 20 postas cuya coordenada cae en su distrito pero lejos de su pueblo: los hogares encuestados por el INEI en ese pueblo dicen tardar 20 minutos o menos, y el mapa de centros poblados o un segundo año de encuesta coincide. Si el registro cambia la coordenada, la corrección deja de usarse.
2. **Centros poblados** (IGN, 136,587 puntos): se quitan 1,733 duplicados (mismo nombre a menos de 500 m, o puntos sin nombre a menos de 50 m).
3. **Red de transporte**: caminos y ríos de OpenStreetMap a través de Overture Maps.
   - Caminos adicionales (versión 1.5): unos 14,400 km detectados por Microsoft en imágenes aéreas que no están en OpenStreetMap ([RoadDetections](https://github.com/microsoft/RoadDetections), ODbL), a 15 km/h. Se descartan los que cruzan un río del mapa y los grupos sueltos de menos de 500 m (`scripts/ms_roads.py`).
   - Los tramos largos se cortan cada 250 m, para que cada centro poblado se una al punto más cercano del camino y no al siguiente cruce (versión 1.5).
   - Velocidad en vehículo (km/h, asfaltado / sin asfaltar / sin dato): autopista 90/50/90, troncal 70/40/65, primaria 60/35/55, secundaria 50/30/40, terciaria 40/25/30, vecinal 30/20/25, residencial 25/20/25, servicio 20/15/20, trocha 20/15/15. Desde la versión 1.5, los caminos sin asfaltar, y los menores sin dato de superficie, usan el 75 % de esa velocidad (ajuste con viajes reportados).
   - Terreno: la velocidad se divide entre (1 + 2 × pendiente del terreno), usando elevación Mapzen (~150 m). El factor 2 se calibró con 12 viajes entre ciudades (Lima–Huancayo, Cusco–Puno, Cusco–Puerto Maldonado, etc.): el modelo queda en promedio 2 % por encima de los tiempos típicos, con un error de ~9 %. Desde la versión 1.2 la pendiente se calcula sobre una elevación suavizada (ventana de 3 × 3 celdas) y la caminata fuera de camino usa una pendiente máxima de 35 %, para no exagerar tramos cortos en laderas.
   - A pie: fórmula de Tobler según la pendiente (máx. 10 % en caminos, 30 % en senderos).
   - Bote: ríos de menos de 400 m de altitud al este de los Andes; 16 km/h si el río tiene nombre, 8 km/h si no (12 y 6 hasta la versión 1.4.1); 10 minutos para embarcar.
   - Desde la versión 1.7, todo viaje en vehículo o bote suma 9 minutos fijos (salir, esperar o conseguir movilidad). A pie no se suma nada.
   - Desde el centro poblado hasta la red se camina en línea recta, con 30 % extra por desvíos, a 80 % de la velocidad de Tobler.
4. **Tiempo de viaje**: algoritmo de Dijkstra con todos los establecimientos como origen; se toma el más cercano en tiempo. Si caminar en línea recta es más rápido, se usa eso.
   - Desde la versión 1.3, las piezas de caminos que OpenStreetMap no conecta con el resto de la red ("islas") se unen al camino principal más cercano con un tramo a pie.
   - El tiempo "en vehículo o bote" nunca es mayor que el tiempo a pie, porque caminar siempre es una opción.
   - **Confianza** de cada centro poblado: *baja* si está a más de 5 km de un camino, o si el tiempo a la posta implica avanzar a menos de 1 km/h en línea recta (señal de senderos que faltan en OpenStreetMap); *media* si está a más de 2 km de un camino, si implica menos de 2 km/h, si su camino más cercano era una isla, o si la posta tiene ubicación aproximada; *alta* en los demás casos. Resultado: 108,265 alta, 22,853 media y 3,736 baja (unas 111,000 personas). Los 9 minutos fijos no cuentan para esta velocidad.
5. **Población**: High Resolution Settlement Layer (HRSL v1.5, Meta y CIESIN), sumada en celdas de ~1 km y asignada al centro poblado más cercano (máx. 10 km) **cuyo tiempo de viaje a la posta se parezca al de la propia celda** (diferencia de hasta la mitad del mayor + 15 min; si ninguno cumple, el más cercano). Así la población de una ciudad no se cuenta en un caserío de ladera vecino con peor acceso (antes pasaba en el borde este de Lima, en los anexos de Jicamarca).
   - Cada provincia se ajusta a la proyección del INEI al 30 de junio de 2022 ([`entradas/POBLACION_PROVINCIAS.csv`](entradas/POBLACION_PROVINCIAS.csv), copiada de [citypopulation.de](https://www.citypopulation.de/en/peru/admin); los totales de los 25 departamentos y el nacional coinciden). `scripts/population3.py` compara cada provincia del mapa terminado con el INEI y detiene el proceso si alguna difiere más de 2 %.
   - HRSL es una capa mundial: desde la versión 1.4.1 se recorta al Perú en su resolución original (~30 m), para no contar pueblos del otro lado de la frontera (por ejemplo Atalaia do Norte, frente a Amelia, en Yavarí).
   - Celdas muy densas (>3,000 personas; >1,000 en Loreto, Ucayali y Madre de Dios) a más de 8 km de cualquier ciudad o capital de distrito se tratan como errores de ubicación de HRSL y se mueven a la ciudad (categoría CIUDAD del IGN) más cercana dentro de 45 km (121 celdas, sobre todo al oeste y al norte de Iquitos).

### Comparación con otros estudios

Carrasco-Escobar y col. (2020, *Frontiers in Public Health*) estimaron una mediana de 39 minutos (RIC 20 a 93) desde los centros poblados hasta la atención primaria. Este mapa da 52 minutos, 9 de ellos de espera. Para hospitales, ese estudio da 152 minutos al nivel secundario y 448 minutos al terciario; este mapa da 170 minutos a cualquier hospital público II o III. La comparación completa, la calibración y un análisis de sensibilidad están en **[VALIDACION.md](VALIDACION.md)**.

### Límites

- Son estimaciones de un modelo, útiles para comparar lugares, no para planear un viaje.
- No consideran clima, estado real de las vías, frecuencia o costo del transporte, ni la corriente de los ríos.
- OpenStreetMap no tiene todos los caminos y senderos rurales; donde faltan, los tiempos salen más altos.
- La población es una estimación. Muchos caseríos pequeños quedan en 0 porque un vecino más cercano absorbe la celda.
- RENIPRESS tiene errores de ubicación; se corrigen los más evidentes, pero pueden quedar otros.

## Diccionario de datos

`datos/descargas/centros_poblados_acceso_salud.csv` (también en GeoJSON):

| Campo | Descripción |
|---|---|
| `id` | Identificador interno del centro poblado en esta versión |
| `centro_poblado`, `distrito`, `provincia`, `departamento` | Nombre y ubicación (IGN) |
| `lat`, `lon` | Coordenadas WGS84 |
| `altitud_m` | Altitud aproximada (m s. n. m.) |
| `poblacion_estimada` | Personas estimadas (HRSL ajustado por provincia) |
| `min_posta_vehiculo_bote` | Minutos hasta la posta pública más cercana en tiempo, en vehículo o bote |
| `posta_cercana_vehiculo`, `posta_cercana_vehiculo_renipress` | Nombre y código RENIPRESS de esa posta |
| `min_posta_a_pie`, `posta_cercana_a_pie_renipress` | Lo mismo, caminando |
| `min_hospital_vehiculo_bote`, `hospital_cercano_vehiculo`, `hospital_cercano_vehiculo_renipress` | Hospital público más cercano en tiempo, en vehículo o bote |
| `min_hospital_a_pie`, `hospital_cercano_a_pie_renipress` | Lo mismo, caminando |
| `km_linea_recta_posta`, `km_linea_recta_hospital` | Distancia en línea recta al más cercano (km) |
| `km_a_camino` | Distancia al camino más cercano (km) |
| `ruta_bote_posta`, `ruta_bote_hospital` | 1 si la ruta más rápida usa bote |
| `confianza` | alta, media o baja (ver Método, punto 4) |
| `min_centro_salud_vehiculo_bote`, `centro_salud_cercano_vehiculo_renipress`, `min_centro_salud_a_pie`, `centro_salud_cercano_a_pie_renipress` | Lo mismo para el centro de salud público más cercano (I-3 o más) |
| `min_hospital_alta_complejidad_…` | Lo mismo para el hospital público de alta complejidad (III) más cercano |
| `…_con_essalud_…` | Columnas `posta`, `centro_salud`, `hospital` y `hospital_alta_complejidad` contando también los establecimientos de EsSalud |

Los datos que usa la página están en `datos/v/` (columnas nacionales: posiciones, población y un archivo por cada tiempo), `datos/d/` (detalle por departamento) y `datos/c/` (establecimientos). La página carga solo lo que necesita para la vista elegida, unos 1 MB comprimido al abrir en lugar de 4 MB.

`datos/descargas/establecimientos_salud.csv`: `codigo_renipress`, `nombre`, `tipo_en_mapa` (posta_publica, hospital_publico u otro), `categoria`, `institucion`, `clasificacion`, `distrito`, `provincia`, `departamento`, `lat`, `lon`, `ubicacion` (registro, aprox_nombre_centro_poblado, aprox_capital_distrito, otra_fuente_abierta o registro_dudoso), `telefono`, `horario`.

## Actualización de datos

- **Automática:** cada mes (día 8) GitHub Actions ejecuta `.github/workflows/actualizar-datos.yml`. Intenta descargar el RENIPRESS más reciente del portal de datos abiertos, usa la última versión de Overture Maps, recalcula todo y publica el mapa. La fecha de los datos aparece en la página (pestaña "Datos y método").
- **Manual,** si el portal bloquea la descarga automática:
  1. Descarga el CSV más reciente de RENIPRESS desde [datosabiertos.gob.pe](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress).
  2. En GitHub, abre `entradas/` → **Add file → Upload files**, sube el archivo con el nombre `RENIPRESS.csv` y edita `entradas/RENIPRESS_FECHA.txt` con el nombre original del archivo (por ejemplo `RENIPRESS_31-12-2026.csv`).
  3. Al guardar (commit), el mapa se recalcula y publica solo, en unos 10 minutos.
- **Local:** `pip install -r requirements.txt && bash scripts/run_all.sh`

## Cómo citar

open-good-works (2026). *Acceso a salud en Perú: tiempo de viaje a postas y hospitales públicos* (versión 1.7) [Conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.24947269

Los datos de citación están en [`CITATION.cff`](CITATION.cff) (GitHub muestra el botón "Cite this repository"). Cada versión publicada se archiva en Zenodo. El DOI [10.5281/zenodo.24947269](https://doi.org/10.5281/zenodo.24947269) apunta siempre a la versión más reciente.

## Fuentes y licencias

| Fuente | Uso | Licencia |
|---|---|---|
| [RENIPRESS, SUSALUD](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress) | Establecimientos | Datos abiertos del Estado peruano |
| [Centros Poblados, IGN](https://www.datosabiertos.gob.pe/dataset/dataset-centros-poblados) | Centros poblados | Datos abiertos del Estado peruano |
| [Overture Maps](https://overturemaps.org) (transporte, agua, divisiones) | Caminos, ríos, límites provinciales | ODbL (© colaboradores de OpenStreetMap) y CDLA |
| [Microsoft RoadDetections](https://github.com/microsoft/RoadDetections) (28/04/2025) | Caminos que faltan en OpenStreetMap | ODbL |
| [Meta / CIESIN HRSL](https://dataforgood.facebook.com/dfg/tools/high-resolution-population-density-maps) v1.5 | Población | CC BY 4.0 |
| INEI, censo 2017 y proyección 2022 por provincia (tomadas de [citypopulation.de](https://www.citypopulation.de/en/peru/admin)) | Población total de cada provincia | Datos públicos del INEI |
| [INEI, encuesta de hogares ENAHO](https://www.datosabiertos.gob.pe/dataset/encuesta-nacional-de-hogares-enaho-2024-instituto-nacional-de-estad%C3%ADstica-e-inform%C3%A1tica-%E2%80%93) 2019 y 2024 | Minutos de espera, ubicación de 20 postas y comprobación de tiempos (solo se publican totales) | Datos públicos del INEI |
| SUSALUD, atenciones por establecimiento (leídas en [datacloud.pe](https://datacloud.pe) y en [emergency_access_peru](https://github.com/pietronavam/emergency_access_peru)) | Revisión de los hospitales de categoría "E" | Datos abiertos del Estado peruano |
| Mapzen Terrain Tiles (AWS Open Data) | Elevación | Ver [atribuciones](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) |
| [juaneladio/peru-geojson](https://github.com/juaneladio/peru-geojson) | Límites departamentales y distritales | Ver repositorio |

Los datos derivados (tiempos de viaje) se publican bajo la [ODbL](https://opendatacommons.org/licenses/odbl/), y el código bajo la licencia MIT (`LICENSE`).

---

## English

**Map:** https://open-good-works.github.io/acceso-salud-peru/

This map estimates travel time from each of Peru's ~135,000 populated places (*centros poblados*) to the nearest **health post**, **health centre**, **hospital** and **referral (level III) hospital**, counting public facilities or public + EsSalud (social security) facilities. It gives times by vehicle or boat and on foot, along with each place's estimated population. The web page is available in Spanish and English (button at the top right, or add `?lang=en` to the link).

**Key results (v1.7, facility data as of 2026-11-30):**
- 5.3 % of people (~1.8 million) live more than 1 hour from a public primary-care facility by vehicle or boat.
- 13.2 % (~4.4 million) live more than 2 hours from a public hospital (level II or III).
- 5.2 % (~1.7 million) live more than 2 hours from a public health centre (I-3 or higher), and 32.3 % (~10.8 million) more than 4 hours from a public referral hospital (III-1 or III-2).
- Adding EsSalud changes little (5.3 %, 13.0 % and, for referral hospitals, 32.2 %), because nearly all its facilities are in towns that already have a public one.

**Method:**
- **Facilities:** active general facilities from the RENIPRESS registry. Levels (each includes the higher ones): health post = I-1+, health centre = I-3+, hospital = II-1 to III-2, referral hospital = III-1/III-2. Specialised institutes (names starting with "Instituto") are excluded. Facilities in an "E" category (II-E, III-E) were reviewed one by one (v1.6): one counts as a hospital if it serves the whole population, has working emergency and inpatient services, and a published source confirms it performs surgery (9 public hospitals, listed with sources in [`entradas/HOSPITALES_E.csv`](entradas/HOSPITALES_E.csv)); 6 more count only as health centres, and 7 single-specialty ones do not count. Since v1.7 the list also covers 16 EsSalud hospitals: 4 count as hospitals, 5 as health centres and 7 do not count. Public means MINSA, regional governments and municipalities; the second network adds EsSalud, which serves only its insured members. Since v1.5 a registry coordinate is kept if it falls in the facility's own district or near a place with the same name; otherwise the facility is located from another registry record or Overture Maps (41), a village with the same name (154) or the district capital (121). Another 51 are kept but flagged as doubtful, and 11 could not be placed. Since v1.7, 20 rural clinics whose registry point is 2 to 37 km from their village are moved to it, based on the INEI household survey and the village map.
- **Places:** 136,587 IGN populated places, with 1,733 duplicates removed.
- **Network:** roads and rivers from OpenStreetMap via Overture Maps. Speeds depend on road class and surface, and slow down with terrain slope, with factor 1/(1 + 2·slope).
- **Extra roads (v1.5):** about 14,400 km detected by Microsoft in aerial images and missing from OpenStreetMap. Lines that cross a mapped river are left out.
- **Village access (v1.5):** long road stretches are cut every 250 m, so a village joins the nearest point of the road instead of the next junction.
- **Waiting time (v1.7):** every vehicle or boat trip gets 9 fixed minutes for leaving home and finding a ride. Fitted to INEI's household survey (ENAHO 2019) and checked with the 2024 answers.
- **Checks:** compared with about 32,900 survey answers, 146 trips reported by health offices and studies, plus 12 intercity trips (see VALIDACION.md). Unpaved and minor roads use 75 % of the class speed as a result.
- **What changed in v1.7:** the 9 minutes above, which raise every national figure a little (the map used to show 3 to 4 minutes in towns where people report 10), the 20 relocated clinics and the EsSalud hospitals. These are corrections; access on the ground did not get worse.
- **What changed in v1.6:** nine public hospitals that were left out now count, including Juanjuí and the main hospital of Huancayo, which puts about 240,000 people more than an hour closer to a hospital; and all 196 provinces now follow INEI's 2022 population projection (Callao had 257,919 people instead of 1,171,648). These are corrections, not better access on the ground.
- **What changed in v1.5.1:** the population of the nine provinces of the Lima region was wrong in the source (Canta, for example, had 270,011 people) and now follows the 2017 census. Travel times are unchanged; people more than 1 hour from a health post go from 4.6 % to 4.5 %.
- **What changed from v1.4.1 to v1.5 (6.0 % to 4.6 %):** a better calculation, not better access on the ground.
- **Walking and boats:** walking follows Tobler's hiking function. Lowland rivers below 400 m are usable by boat at 16 km/h on named rivers and 8 km/h on others.
- **Travel time:** multi-source Dijkstra. Since v1.3, disconnected road fragments in OSM are joined to the main network by a walking link, and vehicle-or-boat time is never longer than walking time.
- **Confidence flag (`confianza`):** low if more than 5 km from a road or the implied straight-line speed is under 1 km/h (a sign of missing trails); medium if more than 2 km from a road, under 2 km/h, snapped to a road fragment, or the facility location is approximate; otherwise high.
- **Population:** HRSL v1.5 aggregated to ~1 km and assigned to the nearest place (within 10 km) whose travel time is similar to the cell's own travel time, so city population is not counted in a remote hillside hamlet next to town. Each province is scaled to INEI's 2022 projection, and the build stops if any province differs by more than 2 %; and implausible isolated dense cells (an HRSL artifact west and north of Iquitos) are moved to the nearest city. Since v1.4.1, HRSL is clipped to Peru at its native ~30 m resolution so border towns in Brazil and Colombia are not counted.

**Benchmark and validation:** Carrasco-Escobar et al. (2020) report a median of 39 minutes to primary care per populated place; this map gives 43. Calibration trips, the full comparison and a sensitivity analysis are in [VALIDACION.md](VALIDACION.md).

**Citation:** open-good-works (2026). *Acceso a salud en Perú: tiempo de viaje a postas y hospitales públicos* (version 1.7) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24947269. The DOI always resolves to the latest version; details in [`CITATION.cff`](CITATION.cff).

**Limits:**
- These are model estimates, not measurements.
- They don't account for weather, road condition, transport frequency or cost, or river current.
- Paths missing from OSM make times higher than reality.
- Population is modelled, not counted.

**Updates:** a GitHub Actions workflow re-runs the pipeline monthly. Manual refresh: upload a new `RENIPRESS.csv` to `entradas/` and the workflow republishes automatically.

**Data dictionary:** see the Spanish table above. Field names are in Spanish (`min_*` = minutes, `km_*` = kilometres, `centro_salud` = health centre, `alta_complejidad` = referral level III, `con_essalud` = public + EsSalud).

**License:** the derived data is under ODbL and the code under MIT.
