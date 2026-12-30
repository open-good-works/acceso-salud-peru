# Population per centro poblado from Meta/CIESIN HRSL:
# 1) dense HRSL cells (>3000 people per ~1 km cell; >1000 in the lowland Amazon departments) with no town (city or district
#    capital) within 8 km are treated as misplaced and moved to the nearest city (IGN category CIUDAD) within 45 km
#    (fixes an HRSL artifact west and north of Iquitos; v1.4.1 moves it to a city, not to a remote district capital);
# 2) each cell goes to the nearest centro poblado within 10 km whose travel time to a posta is similar to the cell's own
#    (|difference| <= half the larger time + 15 min; else simply the nearest). This stops city population being counted
#    in a remote hillside village just outside town (e.g. Lima's eastern edge);
# 3) each province is scaled to its official total (INEI projection for 2022, entradas/POBLACION_PROVINCIAS.csv).
# 4) the finished map is compared with INEI province by province; the build stops if any is more than 2 % off.
import numpy as np, json, os, sys, shapely, shapefile
from scipy.spatial import cKDTree
from common import *
SITE=sys.argv[1]
grid=np.load(os.path.join(CACHE,'hrsl_001.npy')); G=0.01; LAT0,LON0=-19.0,-82.0
iy,ix=np.nonzero(grid>0); pop=grid[iy,ix]; lat=LAT0+(iy+.5)*G; lon=LON0+(ix+.5)*G
O=json.load(open(os.path.join(CACHE,'overture_pe_pop.json')))
provs=[(n,p,shapely.from_geojson(g)) for n,p,g in O['cty']]; assert len(provs)==196 and all(p for _,p,_ in provs),'province without a population'
peru=shapely.union_all([g for _,_,g in provs]).buffer(0.005)
CT=np.load(os.path.join(CACHE,'cell_times.npz')); assert (CT['hy']==iy).all() and (CT['hx']==ix).all()
ctp=CT['p'].astype(float)
inp=shapely.contains_xy(peru,lon,lat); lat,lon,pop,ctp=lat[inp],lon[inp],pop[inp],ctp[inp]
def unit(la,lo):
    la,lo=np.radians(la),np.radians(lo); return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
r=shapefile.Reader(CCPP,encoding='utf-8')
R_=[(sh.points[0][1],sh.points[0][0],rec['CAT_POBLAD']=='CIUDAD',rec['CATEGORIA']=='Capital de Distrito',rec['DEP'] in ('LORETO','UCAYALI','MADRE DE DIOS')) for rec,sh in zip(r.iterRecords(),r.iterShapes()) if sh.points]
km_=lambda d:2*6371*np.arcsin(np.clip(d/2,0,1))
town=np.array([x[:2] for x in R_ if x[2] or x[3]]); city=np.array([x[:2] for x in R_ if x[2]]); allv=np.array([x[:2] for x in R_]); amaz=np.array([x[4] for x in R_])
td,_=cKDTree(unit(town[:,0],town[:,1])).query(unit(lat,lon)); tkm=km_(td)
cd,ci=cKDTree(unit(city[:,0],city[:,1])).query(unit(lat,lon)); ckm=km_(cd)
_,ai=cKDTree(unit(allv[:,0],allv[:,1])).query(unit(lat,lon)); low=amaz[ai]
mis=((pop>3000)|(low&(pop>1000)))&(tkm>8)&(ckm<45)
print('misplaced dense cells',mis.sum(),'people moved',pop[mis].sum().round())
lat=np.where(mis,city[ci,0],lat); lon=np.where(mis,city[ci,1],lon); ctp=np.where(mis,np.nan,ctp)
V=json.load(open(SITE+'/ccpp.json')); n=len(V['lat'])
vlat=np.array(V['lat'])/1e4; vlon=np.array(V['lon'])/1e4
vt=cKDTree(unit(vlat,vlon)); d8,i8=vt.query(unit(lat,lon),k=8); km8=2*6371*np.arcsin(np.clip(d8/2,0,1))
tv=np.array(V['tpc'],float)[i8]; tc=ctp[:,None]
okk=(km8<10)&(np.abs(tv-tc)<=0.5*np.maximum(tv,tc)+15)
pick=np.where(okk.any(1),okk.argmax(1),0); i=i8[np.arange(len(pick)),pick]; km=km8[np.arange(len(pick)),pick]
print('cells not given to their nearest village',int((pick>0).sum()),'people',pop[pick>0].sum().round())
ok=km<10; H=np.bincount(i[ok],weights=pop[ok],minlength=n)
print('HRSL in Peru',pop.sum().round(),'assigned',pop[ok].sum().round())
P=H.copy(); prov_of=-np.ones(n,int)
for pi,(name,tot,g) in enumerate(provs): prov_of[shapely.contains_xy(g,vlon,vlat)]=pi
f=[]
for pi,(name,tot,g) in enumerate(provs):
    m=prov_of==pi; s=H[m].sum()
    if s>0: P[m]=H[m]*tot/s; f.append(tot/s)
print('province factors p5/median/p95',np.percentile(f,[5,50,95]).round(2),'total',P.sum().round())
V['pop']=[int(round(x)) for x in P]
bad=[f'{name}: map {P[prov_of==pi].sum():.0f}, INEI {tot}' for pi,(name,tot,g) in enumerate(provs) if abs(P[prov_of==pi].sum()/tot-1)>0.02]
print('province check:',len(provs)-len(bad),'of',len(provs),'provinces match INEI; people outside every province',P[prov_of<0].sum().round(),'factors min/max',min(f).round(2),max(f).round(2))
if bad: sys.exit('POPULATION CHECK FAILED\n'+'\n'.join(bad))
json.dump(V,open(SITE+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
tpc=np.array(V['tpc']);thc=np.array(V['thc'])
print('people >1h posta',P[tpc>60].sum().round(),(P[tpc>60].sum()/P.sum()).round(3),' >2h hosp',P[thc>120].sum().round(),(P[thc>120].sum()/P.sum()).round(3))
for nm in ['AYACUCHO','LIBERTAD','IQUITOS','SANTA MARIA DEL ALTO  NANAY','PUERTO ALICIA','NUEVA PRIMAVERA']:
    k=[x for x in range(n) if V['n'][x]==nm and -3.95<vlat[x]<-3.45 and -73.7<vlon[x]<-73.1]; print(nm,[int(P[x]) for x in k])
cp_=np.nan_to_num(ctp,nan=0); print('cell-based check: people >1h posta',(pop[cp_>60].sum()/pop.sum()).round(3))
