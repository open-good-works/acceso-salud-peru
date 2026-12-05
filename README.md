# Acceso a salud en Perú

Mapa interactivo del tiempo de viaje estimado desde cada centro poblado del Perú hasta la posta de salud pública y el hospital más cercanos, en vehículo y a pie.

*Interactive map of estimated travel time from every populated place in Peru to the nearest public health post and hospital, by vehicle and on foot.*

## Datos / Data

| Fuente | Qué es | Licencia |
|---|---|---|
| [RENIPRESS, SUSALUD](https://www.datosabiertos.gob.pe/dataset/registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress) (corte 30-11-2026) | Establecimientos de salud con coordenadas | Datos abiertos del Estado peruano |
| [Centros Poblados, IGN](https://www.datosabiertos.gob.pe/dataset/dataset-centros-poblados) (2025) | 135,984 centros poblados | Datos abiertos del Estado peruano |
| [Overture Maps](https://overturemaps.org) transportation, release 2026-11-18 | Red de caminos (derivada de OpenStreetMap) | ODbL, © colaboradores de OpenStreetMap |
| [juaneladio/peru-geojson](https://github.com/juaneladio/peru-geojson) | Límites departamentales | ver repositorio |

Los tiempos de viaje se derivan de OpenStreetMap y se publican bajo la [ODbL](https://opendatacommons.org/licenses/odbl/).

## Método

1. Se usan solo establecimientos con estado ACTIVO y coordenadas. "Posta pública": categoría I-1 o superior, no privada. "Hospital": categoría II/III o con internamiento.
2. Desde cada centro poblado se camina en línea recta al camino más cercano (4 km/h, +30% por desvíos).
3. Por la red de caminos, velocidad según tipo y superficie (p. ej. primaria 60/35 km/h asfaltada/sin asfaltar, trocha 20/15, senderos 3.5 a pie). A pie: 4 km/h por cualquier camino.
4. Dijkstra con múltiples orígenes desde todos los establecimientos; se toma el más cercano en tiempo.

**Límites:** sin pendientes, clima ni ríos navegables (en la selva los tiempos salen más altos que la realidad), y depende de lo completo que esté OpenStreetMap.

## Reconstruir

`scripts/process.py` (establecimientos + centros poblados), `scripts/ov_scan.py` y `ov_fetch.py` (caminos de Overture desde S3), `scripts/travel.py` (tiempos), `scripts/export.py` (descargas). Requiere Python con numpy, scipy, pyshp, shapely, pyarrow. Las rutas de entrada están al inicio de cada script.

## Licencia

Código bajo licencia MIT (ver `LICENSE`). Los datos derivados de OpenStreetMap (tiempos de viaje) están bajo ODbL; los datos del Estado peruano mantienen sus términos de origen.
