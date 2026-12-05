import json, sys, os
from xml.sax.saxutils import escape as x
SITE,OUT=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True)
CJ=json.load(open(SITE+'/clinics.json'));C,tab=CJ['C'],CJ['tab'];V=json.load(open(SITE+'/ccpp.json'))
hm=lambda m:f"{m} min" if m<60 else f"{m//60} h {m%60:02d} min"
n=len(V['lat'])
def vprops(i):
    di,pr,de=tab['place'][V['u'][i]]
    return dict(nombre=V['n'][i],distrito=di,provincia=pr,departamento=de,
      min_posta_vehiculo=V['tpc'][i],posta_cercana=C['n'][V['cpc'][i]],min_posta_a_pie=V['tpw'][i],
      min_hospital_vehiculo=V['thc'][i],hospital_cercano=C['n'][V['chc'][i]],min_hospital_a_pie=V['thw'][i],
      km_linea_recta_posta=V['d1'][i]/10,km_linea_recta_hospital=V['d2'][i]/10,km_a_camino=V['off'][i]/10,poblacion_estimada=V['pop'][i],ruta_con_bote=bool(V['boat'][i]))
feat=lambda lat,lon,p:{"type":"Feature","geometry":{"type":"Point","coordinates":[lon/1e4,lat/1e4]},"properties":p}
json.dump({"type":"FeatureCollection","features":[feat(V['lat'][i],V['lon'][i],vprops(i)) for i in range(n)]},open(OUT+'/centros_poblados_tiempo_a_salud.geojson','w'),ensure_ascii=False)
grp=lambda f:'hospital' if (f>>2)==2 and f&1 else ('posta_publica' if f&2 and f&1 and (f>>2)>=1 else 'otro')
cf=[feat(C['lat'][j],C['lon'][j],dict(nombre=C['n'][j],tipo=grp(C['f'][j]),categoria=tab['cat'][C['c'][j]],institucion=tab['inst'][C['i'][j]],clasificacion=tab['clas'][C['k'][j]],
   distrito=tab['place'][C['u'][j]][0],provincia=tab['place'][C['u'][j]][1],departamento=tab['place'][C['u'][j]][2],telefono=C['t'][j],horario=C['h'][j],codigo_renipress=C['cod'][j])) for j in range(len(C['n']))]
json.dump({"type":"FeatureCollection","features":cf},open(OUT+'/establecimientos_salud_activos.geojson','w'),ensure_ascii=False)
# KML: 2000 farthest by vehicle from posta (skip >5 km from any road? keep, flagged)
idx=sorted([i for i in range(n) if V['pop'][i]>0],key=lambda i:-V['tpc'][i])[:2000]
pm=[]
for i in idx:
    p=vprops(i)
    desc=f"Posta más cercana: {p['posta_cercana']} — {hm(p['min_posta_vehiculo'])} en vehículo, {hm(p['min_posta_a_pie'])} a pie. Hospital: {p['hospital_cercano']} — {hm(p['min_hospital_vehiculo'])} en vehículo. {p['distrito']}, {p['provincia']}, {p['departamento']}."
    desc+=f" Población estimada: ~{p['poblacion_estimada']}."
    if p['ruta_con_bote']: desc+=" La ruta más rápida incluye bote por río."
    pm.append(f"<Placemark><name>{x(p['nombre'] or 'Sin nombre')}</name><description>{x(desc)}</description><ExtendedData>"+"".join(f'<Data name="{k}"><value>{x(str(v))}</value></Data>' for k,v in p.items())+f"</ExtendedData><Point><coordinates>{V['lon'][i]/1e4},{V['lat'][i]/1e4}</coordinates></Point></Placemark>")
open(OUT+'/2000_centros_poblados_mas_lejos_de_posta.kml','w').write('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>2000 centros poblados habitados más lejos de una posta pública (vehículo o bote)</name>'+"".join(pm)+'</Document></kml>')
print(min(V['tpc'][i] for i in idx))
