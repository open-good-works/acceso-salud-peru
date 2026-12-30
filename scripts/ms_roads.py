# Prepares entradas/CAMINOS_MS.parquet: roads seen in aerial images by Microsoft (github.com/microsoft/RoadDetections, ODbL)
# that are not on OpenStreetMap. Run by hand when Microsoft publishes a new version (needs a ~1.3 GB download):
#   curl -O https://usaminedroads.z19.web.core.windows.net/drops/2025.04.28/South_America.zip
#   unzip -p South_America.zip | grep '^PER' > per.tsv && PYTHONPATH=scripts python3 scripts/ms_roads.py per.tsv
# Filters: at least half of the line is >40 m from any mapped road; it does not cross a mapped river (a false crossing would invent a
# bridge); and it belongs to a connected group (ends within 30 m) of at least 0.5 km, which drops most short false detections.
import json, sys, os, numpy as np, shapely, pyarrow as pa, pyarrow.parquet as pq
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from common import *
g=[]
for l in open(sys.argv[1]):
    j=json.loads(l.split('\t',1)[1]); j=j.get('geometry',j)
    if j['type']=='LineString' and len(j['coordinates'])>1: g.append(shapely.LineString(j['coordinates']))
g=np.array(g); L=shapely.length(g)
wkb=lambda f,c='geometry':shapely.from_wkb(pq.read_table(os.path.join(CACHE,f),columns=[c]).column(c).to_numpy(zero_copy_only=False))
n=np.maximum((L/.00045).astype(int),1)+1; ix=np.repeat(np.arange(len(g)),n); k=np.arange(n.sum())-np.repeat(np.r_[0,np.cumsum(n)[:-1]],n)
p=shapely.line_interpolate_point(g[ix],k/(n[ix]-1),normalized=True)
i,d=shapely.STRtree(wkb('peru_roads.parquet')).query_nearest(p,max_distance=.01,return_distance=True,all_matches=False)
D=np.full(len(p),1e4); D[i[0]]=d*110000; g=g[np.bincount(ix,weights=D>40)/n>=.5]
rc=np.array(pq.read_table(os.path.join(CACHE,'peru_rivers.parquet'),columns=['class']).column(0).to_pylist())
x=np.zeros(len(g),bool); x[np.unique(shapely.STRtree(wkb('peru_rivers.parquet')[rc=='river']).query(g,predicate='intersects')[0])]=True; g=g[~x]
m=len(g); e=np.r_[shapely.get_coordinates(shapely.get_point(g,0)),shapely.get_coordinates(shapely.get_point(g,-1))]
I=cKDTree(e*[.978,1]).query_pairs(30/111000,output_type='ndarray')%m
_,lab=connected_components(coo_matrix((np.ones(len(I)),(I[:,0],I[:,1])),shape=(m,m)),directed=False)
L=shapely.length(g)*110; keep=np.bincount(lab,weights=L)[lab]>=.5; g=g[keep]
print('roads kept',len(g),'km',L[keep].sum().round())
pq.write_table(pa.table({'geometry':shapely.to_wkb(shapely.set_precision(g,1e-6))}),os.path.join(ENTRADAS,'CAMINOS_MS.parquet'),compression='zstd')
