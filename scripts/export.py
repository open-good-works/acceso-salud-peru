# Writes the public downloads and meta.json from datos/ccpp.json + datos/clinics.json.
import json, sys, os, csv, io, zipfile, datetime, re
from xml.sax.saxutils import escape as x
from common import *
SITE=sys.argv[1]; OUT=os.path.join(SITE,'descargas'); os.makedirs(OUT,exist_ok=True)
CJ=json.load(open(SITE+'/clinics.json'));C,tab=CJ['C'],CJ['tab'];V=json.load(open(SITE+'/ccpp.json'))
n=len(V['lat'])
grp=lambda f:'hospital_publico' if (f>>2)==2 and f&2 and f&1 else ('posta_publica' if f&2 and f&1 and (f>>2)>=1 else 'otro')
VF=['id','centro_poblado','distrito','provincia','departamento','lat','lon','altitud_m','poblacion_estimada',
    'min_posta_vehiculo_bote','posta_cercana_vehiculo','posta_cercana_vehiculo_renipress','min_posta_a_pie','posta_cercana_a_pie_renipress',
    'min_hospital_vehiculo_bote','hospital_cercano_vehiculo','hospital_cercano_vehiculo_renipress','min_hospital_a_pie','hospital_cercano_a_pie_renipress',
    'km_linea_recta_posta','km_linea_recta_hospital','km_a_camino','ruta_bote_posta','ruta_bote_hospital','confianza']
def vrow(i):
    di,pr,de=tab['place'][V['u'][i]]
    return [i,V['n'][i],di,pr,de,V['lat'][i]/1e4,V['lon'][i]/1e4,V['elev'][i],V['pop'][i],
      V['tpc'][i],C['n'][V['cpc'][i]],C['cod'][V['cpc'][i]],V['tpw'][i],C['cod'][V['cpw'][i]],
      V['thc'][i],C['n'][V['chc'][i]],C['cod'][V['chc'][i]],V['thw'][i],C['cod'][V['chw'][i]],
      V['d1'][i]/10,V['d2'][i]/10,V['off'][i]/10,int(V['boat'][i]&1),int(V['boat'][i]>>1),['alta','media','baja'][V['q'][i]]]
def zipw(name,inner,text):
    zi=zipfile.ZipInfo(inner,date_time=(2026,1,1,0,0,0)); zi.compress_type=zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(os.path.join(OUT,name),'w') as z: z.writestr(zi,text)
b=io.StringIO(); w=csv.writer(b); w.writerow(VF)
for i in range(n): w.writerow(vrow(i))
zipw('centros_poblados_acceso_salud.csv.zip','centros_poblados_acceso_salud.csv','﻿'+b.getvalue())
feats=[{"type":"Feature","geometry":{"type":"Point","coordinates":[V['lon'][i]/1e4,V['lat'][i]/1e4]},"properties":dict(zip(VF,vrow(i)))} for i in range(n)]
zipw('centros_poblados_acceso_salud.geojson.zip','centros_poblados_acceso_salud.geojson',json.dumps({"type":"FeatureCollection","features":feats},ensure_ascii=False))
CF=['codigo_renipress','nombre','tipo_en_mapa','categoria','institucion','clasificacion','distrito','provincia','departamento','lat','lon','ubicacion','telefono','horario']
FX=['registro','aprox_nombre_centro_poblado','aprox_capital_distrito']
with open(os.path.join(OUT,'establecimientos_salud.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(CF)
    for j in range(len(C['n'])):
        di,pr,de=tab['place'][C['u'][j]]
        w.writerow([C['cod'][j],C['n'][j],grp(C['f'][j]),tab['cat'][C['c'][j]],tab['inst'][C['i'][j]],tab['clas'][C['k'][j]],di,pr,de,C['lat'][j]/1e4,C['lon'][j]/1e4,FX[C['fx'][j]],C['t'][j],C['h'][j]])
hm=lambda m:f"{m} min" if m<60 else f"{m//60} h {m%60:02d} min"
idx=sorted([i for i in range(n) if V['pop'][i]>0],key=lambda i:-V['tpc'][i])[:2000]
pm=[]
for i in idx:
    r=dict(zip(VF,vrow(i)))
    d=f"Posta: {r['posta_cercana_vehiculo']} ({hm(r['min_posta_vehiculo_bote'])} en vehículo o bote). Hospital público: {r['hospital_cercano_vehiculo']} ({hm(r['min_hospital_vehiculo_bote'])}). Población estimada ~{r['poblacion_estimada']}. {r['distrito']}, {r['provincia']}, {r['departamento']}."
    pm.append(f"<Placemark><name>{x(r['centro_poblado'] or 'Sin nombre')}</name><description>{x(d)}</description><ExtendedData>"+"".join(f'<Data name="{k}"><value>{x(str(v))}</value></Data>' for k,v in r.items())+f"</ExtendedData><Point><coordinates>{r['lon']},{r['lat']}</coordinates></Point></Placemark>")
open(os.path.join(OUT,'2000_centros_poblados_mas_lejos_de_posta.kml'),'w').write('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>2000 centros poblados habitados más lejos de una posta pública (vehículo o bote)</name>'+"".join(pm)+'</Document></kml>')
m=re.search(r'(\d{2})-(\d{2})-(\d{4})',open(os.path.join(ENTRADAS,'RENIPRESS_FECHA.txt')).read()) if os.path.exists(os.path.join(ENTRADAS,'RENIPRESS_FECHA.txt')) else None
old=json.load(open(SITE+'/meta.json')) if os.path.exists(SITE+'/meta.json') else {}
meta=dict(old,renipress=f'{m.group(3)}-{m.group(2)}-{m.group(1)}' if m else old.get('renipress',''),ccpp_ign='2025-04-01',overture=OVERTURE,hrsl='v1.5',elevacion='Mapzen Terrain Tiles z10',
  generado=datetime.date.today().isoformat(),k_terreno=float(os.environ.get('K','2.0')),version=os.environ.get('VERSION',old.get('version','1.1')))
json.dump(meta,open(SITE+'/meta.json','w'),ensure_ascii=False)
print('exports ok',meta)
