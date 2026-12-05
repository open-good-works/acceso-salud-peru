import numpy as np, json, os, sys, shapely
from scipy.spatial import cKDTree
SITE=sys.argv[1]
grid=np.load(os.path.expanduser('~/ov/hrsl_001.npy')); G=0.01; LAT0,LON0=-19.0,-82.0
iy,ix=np.nonzero(grid>0); pop=grid[iy,ix]; lat=LAT0+(iy+.5)*G; lon=LON0+(ix+.5)*G
gj=json.load(open(SITE+'/departamentos.json')); peru=shapely.union_all([shapely.from_geojson(json.dumps(f['geometry'])) for f in gj['features']]).buffer(0.01)
inp=shapely.contains_xy(peru,lon,lat); print('cells',len(pop),'in Peru',inp.sum(),'pop in Peru',pop[inp].sum().round())
lat,lon,pop=lat[inp],lon[inp],pop[inp]
V=json.load(open(SITE+'/ccpp.json'))
def unit(la,lo):
    la,lo=np.radians(la),np.radians(lo); return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
t=cKDTree(unit(np.array(V['lat'])/1e4,np.array(V['lon'])/1e4)); d,i=t.query(unit(lat,lon)); km=2*6371*np.arcsin(np.clip(d/2,0,1))
ok=km<10; P=np.bincount(i[ok],weights=pop[ok],minlength=len(V['lat']))
print('assigned share',pop[ok].sum()/pop.sum(),'villages with pop>0',(P>0).mean())
V['pop']=[int(round(x)) for x in P]
json.dump(V,open(SITE+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
tpc=np.array(V['tpc']);thc=np.array(V['thc'])
print('people >1h posta car',P[tpc>60].sum().round(),P[tpc>60].sum()/P.sum(),' >2h hosp',P[thc>120].sum().round(),P[thc>120].sum()/P.sum())
srt=np.argsort(-P)[:5]; print([(V['n'][k],int(P[k])) for k in srt])
