# Acceso a salud en Perú

**Mapa:** https://open-good-works.github.io/acceso-salud-peru/

Tiempo de viaje estimado desde cada uno de los ~135,000 centros poblados del Perú hasta la **posta pública** y el **hospital público** más cercanos, en vehículo o bote y a pie, con la población estimada de cada lugar.

*English summary below ([jump](#english)).*

## Para quién es

| Quién | Qué puede hacer |
|---|---|
| Planificadores de salud (DIRESA, redes, municipios) | Filtrar por departamento, provincia o distrito; ver un ranking de las zonas con más personas lejos de atención; descargar la tabla en CSV. |
| ONG y brigadas | Pestaña **Ranking → Por centro poblado**: lista de lugares habitados ordenados por prioridad (personas × tiempo de más), para ubicar campañas o servicios móviles. |
| Investigadores | Descargas completas (CSV, GeoJSON), diccionario de datos, código y método reproducible (`scripts/`). |
| Estudiantes y público | "Cómo leer este mapa" en la página, en lenguaje simple. |

## Resultados principales (versión 1.2, datos de establecimientos al 30/11/2026)

- **6.4 %** de la población (~2.1 millones de personas) vive a más de **1 hora** de una posta pública, en vehículo o bote.
- **14.8 %** (~4.9 millones) vive a más de **2 horas** de un hospital público (categoría II o III).
- Por centro poblado, la mediana es 57 minutos a una posta y 2 h 56 min a un hospital público; como la mayoría de la población vive en ciudades, la mediana por persona es de 4 y 12 minutos.

## Método

1. **Establecimientos** (RENIPRESS, SUSALUD): solo estado ACTIVO.
   - *Posta pública*: MINSA, gobiernos regionales o municipalidades, categoría I-1 en adelante, con o sin internamiento.
   - *Hospital público*: las mismas instituciones, categorías II-1, II-2, III-1 y III-2 (sin institutos especializados "E").
   - EsSalud, sanidades de FF.AA. y policía, INPE y privados se muestran en el mapa pero no se usan como destino, porque no atienden a toda la población.
   - 296 establecimientos públicos sin coordenadas, o con coordenadas a más de 15 km de cualquier centro poblado de su propio distrito, se reubicaron: en el centro poblado del mismo nombre de su distrito (106) o, si no hay, en la capital del distrito (190). Se marcan en los datos (`ubicacion`). 11 no se pudieron ubicar.
2. **Centros poblados** (IGN, 136,587 puntos): se quitan 1,733 duplicados (mismo nombre a menos de 500 m, o puntos sin nombre a menos de 50 m).
3. **Red de transporte**: caminos y ríos de OpenStreetMap a través de Overture Maps.
   - Velocidad en vehículo (km/h, asfaltado / sin asfaltar / sin dato): autopista 90/50/90, troncal 70/40/65, primaria 60/35/55, secundaria 50/30/40, terciaria 40/25/30, vecinal 30/20/25, residencial 25/20/25, servicio 20/15/20, trocha 20/15/15.
   - Terreno: la velocidad se divide entre (1 + 2 × pendiente del terreno), usando elevación Mapzen (~150 m). El factor 2 se calibró con 12 viajes entre ciudades (Lima–Huancayo, Cusco–Puno, Cusco–Puerto Maldonado, etc.): el modelo queda en promedio 2 % por encima de los tiempos típicos, con un error de ~9 %. Desde la versión 1.2 la pendiente se calcula sobre una elevación suavizada (ventana de 3 × 3 celdas) y la caminata fuera de camino usa una pendiente máxima de 35 %, para no exagerar tramos cortos en laderas.
   - A pie: fórmula de Tobler según la pendiente (máx. 10 % en caminos, 30 % en senderos).
   - Bote: ríos de menos de 400 m de altitud al este de los Andes; 12 km/h si el río tiene nombre, 6 km/h si no; 10 minutos para embarcar.
   - Desde el centro poblado hasta la red se camina en línea recta, con 30 % extra por desvíos, a 80 % de la velocidad de Tobler.
4. **Tiempo de viaje**: algoritmo de Dijkstra con todos los establecimientos como origen; se toma el más cercano en tiempo. Si caminar en línea recta es más rápido, se usa eso.
5. **Población**: High Resolution Settlement Layer (HRSL v1.5, Meta y CIESIN), sumada en celdas de ~1 km y asignada al centro poblado más cercano (máx. 10 km).
   - Cada provincia se ajusta a su población oficial (datos censales vía Overture Maps).
   - Celdas muy densas (>3,000 personas) a más de 8 km de cualquier ciudad o capital de distrito se tratan como errores de ubicación de HRSL y se mueven a la ciudad más cercana (60 celdas, sobre todo al oeste de Iquitos).

### Comparación con otros estudios

Carrasco-Escobar y col. (2020, *Frontiers in Public Health*) estimaron una mediana de 39 minutos (RIC 20 a 93) desde los centros poblados hasta la atención primaria. Este mapa da 57 minutos. La diferencia se explica sobre todo porque incluye más caseríos y estancias pequeñas de altura de la capa del IGN, y porque modela la caminata en pendiente. Para hospitales, ese estudio da 152 minutos al nivel secundario y 448 minutos al terciario. Este mapa da 176 minutos a cualquier hospital público II o III.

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

`datos/descargas/establecimientos_salud.csv`: `codigo_renipress`, `nombre`, `tipo_en_mapa` (posta_publica, hospital_publico u otro), `categoria`, `institucion`, `clasificacion`, `distrito`, `provincia`, `departamento`, `lat`, `lon`, `ubicacion` (registro, aprox_nombre_centro_poblado o aprox_capital_distrito), `telefono`, `horario`.

## Actualización de datos

- **Automática:** cada mes (día 8) GitHub Actions ejecuta `.github/workflows/actualizar-datos.yml`. Intenta descargar el RENIPRESS más reciente del portal de datos abiertos, usa la última versión de Overture Maps, recalcula todo y publica el mapa. La fecha de los datos aparece en la página (pestaña "Datos y método").
- **Manual,** si el portal bloquea la descarga automática:
  1. Descarga el CSV más reciente de RENIPRESS desde [datosabiertos.gob.pe](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress).
  2. En GitHub, abre `entradas/` → **Add file → Upload files**, sube el archivo con el nombre `RENIPRESS.csv` y edita `entradas/RENIPRESS_FECHA.txt` con el nombre original del archivo (por ejemplo `RENIPRESS_31-12-2026.csv`).
  3. Al guardar (commit), el mapa se recalcula y publica solo, en unos 10 minutos.
- **Local:** `pip install -r requirements.txt && bash scripts/run_all.sh`

## Cómo citar

open-good-works (2026). *Acceso a salud en Perú: tiempo de viaje a postas y hospitales públicos*, versión 1.2. https://open-good-works.github.io/acceso-salud-peru/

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

This map estimates travel time from each of Peru's ~135,000 populated places (*centros poblados*) to the nearest **public primary-care facility** and the nearest **public hospital**. It gives times by vehicle or boat and on foot, along with each place's estimated population.

**Key results (v1.2, facility data as of 2026-11-30):**
- 6.4 % of people (~2.1 million) live more than 1 hour from a public primary-care facility by vehicle or boat.
- 14.8 % (~4.9 million) live more than 2 hours from a public hospital (level II or III).

**Method:**
- **Facilities:** active facilities from the RENIPRESS registry. Public means MINSA, regional governments and municipalities. Hospitals are levels II-1 to III-2. 296 public facilities with missing or implausible coordinates were relocated to a matching village or to the district capital, and flagged.
- **Places:** 136,587 IGN populated places, with 1,733 duplicates removed.
- **Network:** roads and rivers from OpenStreetMap via Overture Maps. Speeds depend on road class and surface, and slow down with terrain slope, with factor 1/(1 + 2·slope).
- **Calibration:** checked against 12 intercity trips (mean error ~10 %).
- **Walking and boats:** walking follows Tobler's hiking function. Lowland rivers below 400 m are usable by boat at 12 km/h on named rivers and 6 km/h on others.
- **Travel time:** multi-source Dijkstra.
- **Population:** HRSL v1.5 aggregated to ~1 km and assigned to the nearest place. Each province is scaled to its census-based total, and implausible isolated dense cells (an HRSL artifact west of Iquitos) are moved to the nearest town.

**Benchmark:** Carrasco-Escobar et al. (2020) report a median of 39 minutes to primary care per populated place. This map gives 57 minutes, mainly because it includes more small high-altitude hamlets and models walking on slopes.

**Limits:**
- These are model estimates, not measurements.
- They don't account for weather, road condition, transport frequency or cost, or river current.
- Paths missing from OSM make times higher than reality.
- Population is modelled, not counted.

**Updates:** a GitHub Actions workflow re-runs the pipeline monthly. Manual refresh: upload a new `RENIPRESS.csv` to `entradas/` and the workflow republishes automatically.

**Data dictionary:** see the Spanish table above. Field names are in Spanish (`min_*` = minutes, `km_*` = kilometres).

**License:** the derived data is under ODbL and the code under MIT.
