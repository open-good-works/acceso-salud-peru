import rasterio, numpy as np, time, os, sys, json, shapely
from rasterio.windows import from_bounds, Window
from concurrent.futures import ThreadPoolExecutor
from common import *
os.environ['AWS_NO_SIGN_REQUEST']='YES'; os.environ['GDAL_DISABLE_READDIR_ON_OPEN']='EMPTY_DIR'; os.environ.setdefault('CURL_CA_BUNDLE','/etc/ssl/certs/ca-certificates.crt')
B='/vsicurl/https://dataforgood-fb-data.s3.amazonaws.com/hrsl-cogs/hrsl_general/v1.5/'
tiles=['cog_globallat_-10_lon_-70_general-v1.5.5.tif','cog_globallat_-10_lon_-80_general-v1.5.5.tif','cog_globallat_0_lon_-80_general-v1.5.4.tif',
 'cog_globallat_-20_lon_-80_general-v1.5.4.tif','cog_globallat_0_lon_-70_general-v1.5.4.tif','cog_globallat_-10_lon_-90_general-v1.5.5.tif','cog_globallat_-20_lon_-70_general-v1.5.4.tif']
G=0.01; LAT0,LON0=-19.0,-82.0; NY,NX=int(20/G),int(14/G)  # -19..1, -82..-68
grid=np.zeros((NY,NX))
# keep only HRSL pixels (~30 m) inside Peru, so towns across the border (Atalaia do Norte, Benjamin Constant, Tabatinga/Leticia...)
# are not counted in Peruvian villages; a 0.001 deg (~110 m) margin keeps coastal pixels
O=json.load(open(os.path.join(CACHE,'overture_pe_pop.json')))
PERU=shapely.union_all([shapely.from_geojson(g) for _,p,g in O['cty'] if p]).buffer(0.001)
def job(args):
    t,lat,lon=args
    with rasterio.open(B+t) as r:
        b=r.bounds
        W,E,S,N=max(lon,b.left),min(lon+1,b.right),max(lat,b.bottom),min(lat+1,b.top)
        if W>=E or S>=N: return None
        w=from_bounds(W,S,E,N,r.transform).round_offsets().round_lengths()
        a=r.read(1,window=w,boundless=False)
        if a.size==0: return None
        tr=r.window_transform(w)
        ys,xs=np.nonzero(np.nan_to_num(a)>0)
        if len(ys)==0: return None
        v=a[ys,xs]; lon_=tr.c+(xs+.5)*tr.a; lat_=tr.f+(ys+.5)*tr.e
        box=shapely.box(W,S,E,N)
        if not PERU.intersects(box): return None
        if not PERU.contains(box):
            part=PERU.intersection(box)
            shapely.prepare(part); k=shapely.contains_xy(part,lon_,lat_); lat_,lon_,v=lat_[k],lon_[k],v[k]
        return lat_,lon_,v
jobs=[(t,lat,lon) for t in tiles for lat in range(-19,1) for lon in range(-82,-68)]
t0=time.time();done=0
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(job,jobs):
        done+=1
        if res is None: continue
        lat_,lon_,v=res
        iy=((lat_-LAT0)/G).astype(int); ix=((lon_-LON0)/G).astype(int)
        ok=(iy>=0)&(iy<NY)&(ix>=0)&(ix<NX)
        np.add.at(grid,(iy[ok],ix[ok]),v[ok])
        if done%100==0: print(done,len(jobs),round(time.time()-t0),flush=True)
np.save(os.path.join(CACHE,'hrsl_001.npy'),grid); print('total',grid.sum(),time.time()-t0)
