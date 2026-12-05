# Population per centro poblado from Meta/CIESIN HRSL:
# 1) dense HRSL cells (>3000 people per ~1 km cell) with no town (city or district capital) farther than 8 km are
#    treated as misplaced and moved to the nearest town within 40 km (fixes e.g. an HRSL artifact west of Iquitos);
# 2) each cell goes to the nearest centro poblado within 10 km;
# 3) each province is scaled to its census-based total (Overture Maps divisions).
import numpy as np, json, os, sys, shapely, shapefile
from scipy.spatial import cKDTree
from common import *
SITE=sys.argv[1]
grid=np.load(os.path.join(CACHE,'hrsl_001.npy')); G=0.01; LAT0,LON0=-19.0,-82.0
iy,ix=np.nonzero(grid>0); pop=grid[iy,ix]; lat=LAT0+(iy+.5)*G; lon=LON0+(ix+.5)*G
O=json.load(open(os.path.join(CACHE,'overture_pe_pop.json')))
provs=[(n,p,shapely.from_geojson(g)) for n,p,g in O['cty'] if p]
peru=shapely.union_all([g for _,_,g in provs]).buffer(0.005)
inp=shapely.contains_xy(peru,lon,lat); lat,lon,pop=lat[inp],lon[inp],pop[inp]
def unit(la,lo):
    la,lo=np.radians(la),np.radians(lo); return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
r=shapefile.Reader(CCPP,encoding='utf-8')
town=np.array([[sh.points[0][1],sh.points[0][0]] for rec,sh in zip(r.iterRecords(),r.iterShapes()) if sh.points and (rec['CAT_POBLAD']=='CIUDAD' or rec['CATEGORIA']=='Capital de Distrito')])
tt=cKDTree(unit(town[:,0],town[:,1])); td,ti=tt.query(unit(lat,lon)); tkm=2*6371*np.arcsin(np.clip(td/2,0,1))
mis=(pop>3000)&(tkm>8)&(tkm<40)
print('misplaced dense cells',mis.sum(),'people moved',pop[mis].sum().round())
lat=np.where(mis,town[ti,0],lat); lon=np.where(mis,town[ti,1],lon)
V=json.load(open(SITE+'/ccpp.json')); n=len(V['lat'])
vlat=np.array(V['lat'])/1e4; vlon=np.array(V['lon'])/1e4
vt=cKDTree(unit(vlat,vlon)); d,i=vt.query(unit(lat,lon)); km=2*6371*np.arcsin(np.clip(d/2,0,1))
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
json.dump(V,open(SITE+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
tpc=np.array(V['tpc']);thc=np.array(V['thc'])
print('people >1h posta',P[tpc>60].sum().round(),(P[tpc>60].sum()/P.sum()).round(3),' >2h hosp',P[thc>120].sum().round(),(P[thc>120].sum()/P.sum()).round(3))
for nm in ['AYACUCHO','LIBERTAD','IQUITOS']:
    k=[x for x in range(n) if V['n'][x]==nm and -3.95<vlat[x]<-3.6 and -73.7<vlon[x]<-73.1]; print(nm,[int(P[x]) for x in k])
