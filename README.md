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

## Resultados principales (versión 1.4.1, datos de establecimientos al 30/11/2026)

- **6.0 %** de la población (~2.0 millones de personas) vive a más de **1 hora** de una posta pública, en vehículo o bote.
- **14.4 %** (~4.8 millones) vive a más de **2 horas** de un hospital público (categoría II o III).
- **5.2 %** (~1.7 millones) vive a más de **2 horas** de un centro de salud público (I-3 o más).
- **37.0 %** (~12.3 millones) vive a más de **4 horas** de un hospital público de alta complejidad (III-1 o III-2).
- Sumar **EsSalud** cambia poco: 6.0 % sigue a más de 1 hora de una posta y 14.1 % a más de 2 horas de un hospital, porque casi todos sus establecimientos están en ciudades que ya tienen uno público. Donde más ayuda es en alta complejidad (33.5 % a más de 4 horas).
- Por centro poblado, la mediana es 56 minutos a una posta y 2 h 54 min a un hospital público; como la mayoría de la población vive en ciudades, la mediana por persona es de 4 y 12 minutos.

## Método

1. **Establecimientos** (RENIPRESS, SUSALUD): solo estado ACTIVO.
   - Cuatro **niveles** (categorías del Ministerio de Salud; cada nivel incluye los superiores): *posta* = I-1 en adelante; *centro de salud* = I-3 en adelante; *hospital* = II-1, II-2, III-1 y III-2; *alta complejidad* = III-1 y III-2. Solo establecimientos generales (con o sin internamiento); no cuentan las categorías "E" ni los institutos especializados (nombre que empieza con "Instituto"), aunque estén registrados como III-2 (desde la versión 1.4).
   - Dos **redes**: *pública* = MINSA, gobiernos regionales y municipalidades, que atienden a toda la población (incluido el SIS); *pública + EsSalud* suma el Seguro Social, que atiende solo a sus asegurados. Sanidades de FF.AA. y policía, INPE y privados se muestran en el mapa pero no se usan como destino.
   - 330 establecimientos públicos y de EsSalud sin coordenadas, o con coordenadas a más de 15 km de cualquier centro poblado de su propio distrito, se reubicaron: en el centro poblado del mismo nombre de su distrito (118) o, si no hay, en la capital del distrito (212). Se marcan en los datos (`ubicacion`). 13 no se pudieron ubicar.
2. **Centros poblados** (IGN, 136,587 puntos): se quitan 1,733 duplicados (mismo nombre a menos de 500 m, o puntos sin nombre a menos de 50 m).
3. **Red de transporte**: caminos y ríos de OpenStreetMap a través de Overture Maps.
   - Velocidad en vehículo (km/h, asfaltado / sin asfaltar / sin dato): autopista 90/50/90, troncal 70/40/65, primaria 60/35/55, secundaria 50/30/40, terciaria 40/25/30, vecinal 30/20/25, residencial 25/20/25, servicio 20/15/20, trocha 20/15/15.
   - Terreno: la velocidad se divide entre (1 + 2 × pendiente del terreno), usando elevación Mapzen (~150 m). El factor 2 se calibró con 12 viajes entre ciudades (Lima–Huancayo, Cusco–Puno, Cusco–Puerto Maldonado, etc.): el modelo queda en promedio 2 % por encima de los tiempos típicos, con un error de ~9 %. Desde la versión 1.2 la pendiente se calcula sobre una elevación suavizada (ventana de 3 × 3 celdas) y la caminata fuera de camino usa una pendiente máxima de 35 %, para no exagerar tramos cortos en laderas.
   - A pie: fórmula de Tobler según la pendiente (máx. 10 % en caminos, 30 % en senderos).
   - Bote: ríos de menos de 400 m de altitud al este de los Andes; 12 km/h si el río tiene nombre, 6 km/h si no; 10 minutos para embarcar.
   - Desde el centro poblado hasta la red se camina en línea recta, con 30 % extra por desvíos, a 80 % de la velocidad de Tobler.
4. **Tiempo de viaje**: algoritmo de Dijkstra con todos los establecimientos como origen; se toma el más cercano en tiempo. Si caminar en línea recta es más rápido, se usa eso.
   - Desde la versión 1.3, las piezas de caminos que OpenStreetMap no conecta con el resto de la red (13,149 "islas", casi todas a menos de 200 m) se unen al camino principal más cercano con un tramo a pie.
   - El tiempo "en vehículo o bote" nunca es mayor que el tiempo a pie, porque caminar siempre es una opción.
   - **Confianza** de cada centro poblado: *baja* si está a más de 5 km de un camino, o si el tiempo a la posta implica avanzar a menos de 1 km/h en línea recta (señal de senderos que faltan en OpenStreetMap); *media* si está a más de 2 km de un camino, si implica menos de 2 km/h, si su camino más cercano era una isla, o si la posta tiene ubicación aproximada; *alta* en los demás casos. Resultado: 98,409 alta, 29,741 media y 6,704 baja (unas 178,000 personas).
5. **Población**: High Resolution Settlement Layer (HRSL v1.5, Meta y CIESIN), sumada en celdas de ~1 km y asignada al centro poblado más cercano (máx. 10 km) **cuyo tiempo de viaje a la posta se parezca al de la propia celda** (diferencia de hasta la mitad del mayor + 15 min; si ninguno cumple, el más cercano). Así la población de una ciudad no se cuenta en un caserío de ladera vecino con peor acceso (antes pasaba en el borde este de Lima, en los anexos de Jicamarca).
   - Cada provincia se ajusta a su población oficial (datos censales vía Overture Maps).
   - HRSL es una capa mundial: desde la versión 1.4.1 se recorta al Perú en su resolución original (~30 m), para no contar pueblos del otro lado de la frontera (por ejemplo Atalaia do Norte, frente a Amelia, en Yavarí).
   - Celdas muy densas (>3,000 personas; >1,000 en Loreto, Ucayali y Madre de Dios) a más de 8 km de cualquier ciudad o capital de distrito se tratan como errores de ubicación de HRSL y se mueven a la ciudad (categoría CIUDAD del IGN) más cercana dentro de 45 km (121 celdas, sobre todo al oeste y al norte de Iquitos).

### Comparación con otros estudios

Carrasco-Escobar y col. (2020, *Frontiers in Public Health*) estimaron una mediana de 39 minutos (RIC 20 a 93) desde los centros poblados hasta la atención primaria. Este mapa da 56 minutos. Para hospitales, ese estudio da 152 minutos al nivel secundario y 448 minutos al terciario; este mapa da 174 minutos a cualquier hospital público II o III. La comparación completa, la calibración y un análisis de sensibilidad están en **[VALIDACION.md](VALIDACION.md)**.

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

`datos/descargas/establecimientos_salud.csv`: `codigo_renipress`, `nombre`, `tipo_en_mapa` (posta_publica, hospital_publico u otro), `categoria`, `institucion`, `clasificacion`, `distrito`, `provincia`, `departamento`, `lat`, `lon`, `ubicacion` (registro, aprox_nombre_centro_poblado o aprox_capital_distrito), `telefono`, `horario`.

## Actualización de datos

- **Automática:** cada mes (día 8) GitHub Actions ejecuta `.github/workflows/actualizar-datos.yml`. Intenta descargar el RENIPRESS más reciente del portal de datos abiertos, usa la última versión de Overture Maps, recalcula todo y publica el mapa. La fecha de los datos aparece en la página (pestaña "Datos y método").
- **Manual,** si el portal bloquea la descarga automática:
  1. Descarga el CSV más reciente de RENIPRESS desde [datosabiertos.gob.pe](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress).
  2. En GitHub, abre `entradas/` → **Add file → Upload files**, sube el archivo con el nombre `RENIPRESS.csv` y edita `entradas/RENIPRESS_FECHA.txt` con el nombre original del archivo (por ejemplo `RENIPRESS_31-12-2026.csv`).
  3. Al guardar (commit), el mapa se recalcula y publica solo, en unos 10 minutos.
- **Local:** `pip install -r requirements.txt && bash scripts/run_all.sh`

## Cómo citar

open-good-works (2026). *Acceso a salud en Perú: tiempo de viaje a postas y hospitales públicos* (versión 1.4.1) [Conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.24947269

Los datos de citación están en [`CITATION.cff`](CITATION.cff) (GitHub muestra el botón "Cite this repository"). Cada versión publicada se archiva en Zenodo. El DOI [10.5281/zenodo.24947269](https://doi.org/10.5281/zenodo.24947269) apunta siempre a la versión más reciente.

## Fuentes y licencias

| Fuente | Uso | Licencia |
|---|---|---|
| [RENIPRESS, SUSALUD](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress) | Establecimientos | Datos abiertos del Estado peruano |
| [Centros Poblados, IGN](https://www.datosabiertos.gob.pe/dataset/dataset-centros-poblados) | Centros poblados | Datos abiertos del Estado peruano |
| [Overture Maps](https://overturemaps.org) (transporte, agua, divisiones) | Caminos, ríos, población provincial | ODbL (© colaboradores de OpenStreetMap) y CDLA |
| [Meta / CIESIN HRSL](https://dataforgood.facebook.com/dfg/tools/high-resolution-population-density-maps) v1.5 | Población | CC BY 4.0 |
| Mapzen Terrain Tiles (AWS Open Data) | Elevación | Ver [atribuciones](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) |
| [juaneladio/peru-geojson](https://github.com/juaneladio/peru-geojson) | Límites departamentales | Ver repositorio |

Los datos derivados (tiempos de viaje) se publican bajo la [ODbL](https://opendatacommons.org/licenses/odbl/), y el código bajo la licencia MIT (`LICENSE`).

---

## English

**Map:** https://open-good-works.github.io/acceso-salud-peru/

This map estimates travel time from each of Peru's ~135,000 populated places (*centros poblados*) to the nearest **health post**, **health centre**, **hospital** and **referral (level III) hospital**, counting public facilities or public + EsSalud (social security) facilities. It gives times by vehicle or boat and on foot, along with each place's estimated population. The web page is available in Spanish and English (button at the top right, or add `?lang=en` to the link).

**Key results (v1.4.1, facility data as of 2026-11-30):**
- 6.0 % of people (~2.0 million) live more than 1 hour from a public primary-care facility by vehicle or boat.
- 14.4 % (~4.8 million) live more than 2 hours from a public hospital (level II or III).
- 5.2 % (~1.7 million) live more than 2 hours from a public health centre (I-3 or higher), and 37.0 % (~12.3 million) more than 4 hours from a public referral hospital (III-1 or III-2).
- Adding EsSalud changes little (6.0 % and 14.1 %), because nearly all its facilities are in towns that already have a public one; it helps most for referral hospitals (33.5 % more than 4 hours).

**Method:**
- **Facilities:** active general facilities from the RENIPRESS registry. Levels (each includes the higher ones): health post = I-1+, health centre = I-3+, hospital = II-1 to III-2, referral hospital = III-1/III-2. Specialised institutes ("E" categories, or names starting with "Instituto") are excluded. Public means MINSA, regional governments and municipalities; the second network adds EsSalud, which serves only its insured members. 330 public and EsSalud facilities with missing or implausible coordinates were relocated to a matching village or to the district capital, and flagged.
- **Places:** 136,587 IGN populated places, with 1,733 duplicates removed.
- **Network:** roads and rivers from OpenStreetMap via Overture Maps. Speeds depend on road class and surface, and slow down with terrain slope, with factor 1/(1 + 2·slope).
- **Calibration:** checked against 12 intercity trips (mean error ~10 %).
- **Walking and boats:** walking follows Tobler's hiking function. Lowland rivers below 400 m are usable by boat at 12 km/h on named rivers and 6 km/h on others.
- **Travel time:** multi-source Dijkstra. Since v1.3, 13,149 disconnected road fragments in OSM are joined to the main network by a walking link, and vehicle-or-boat time is never longer than walking time.
- **Confidence flag (`confianza`):** low if more than 5 km from a road or the implied straight-line speed is under 1 km/h (a sign of missing trails); medium if more than 2 km from a road, under 2 km/h, snapped to a road fragment, or the facility location is approximate; otherwise high.
- **Population:** HRSL v1.5 aggregated to ~1 km and assigned to the nearest place (within 10 km) whose travel time is similar to the cell's own travel time, so city population is not counted in a remote hillside hamlet next to town. Each province is scaled to its census-based total, and implausible isolated dense cells (an HRSL artifact west and north of Iquitos) are moved to the nearest city. Since v1.4.1, HRSL is clipped to Peru at its native ~30 m resolution so border towns in Brazil and Colombia are not counted.

**Benchmark and validation:** Carrasco-Escobar et al. (2020) report a median of 39 minutes to primary care per populated place; this map gives 56. Calibration trips, the full comparison and a sensitivity analysis are in [VALIDACION.md](VALIDACION.md).

**Citation:** open-good-works (2026). *Acceso a salud en Perú: tiempo de viaje a postas y hospitales públicos* (version 1.4.1) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24947269. The DOI always resolves to the latest version; details in [`CITATION.cff`](CITATION.cff).

**Limits:**
- These are model estimates, not measurements.
- They don't account for weather, road condition, transport frequency or cost, or river current.
- Paths missing from OSM make times higher than reality.
- Population is modelled, not counted.

**Updates:** a GitHub Actions workflow re-runs the pipeline monthly. Manual refresh: upload a new `RENIPRESS.csv` to `entradas/` and the workflow republishes automatically.

**Data dictionary:** see the Spanish table above. Field names are in Spanish (`min_*` = minutes, `km_*` = kilometres, `centro_salud` = health centre, `alta_complejidad` = referral level III, `con_essalud` = public + EsSalud).

**License:** the derived data is under ODbL and the code under MIT.
