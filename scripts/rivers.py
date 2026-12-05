import pyarrow.parquet as pq, shapely, numpy as np, os, math, collections
from common import *
T=pq.read_table(os.path.join(CACHE,'peru_rivers.parquet'))
g=shapely.from_wkb(T.column('geometry').to_numpy(zero_copy_only=False))
cls=np.array(T.column('class').to_pylist()); inter=np.array([x is True for x in T.column('is_intermittent').to_pylist()])
nm=[(n or {}).get('primary') or '' for n in T.column('names').to_pylist()]
keep=(shapely.get_type_id(g)==1)&(cls=='river')&~inter
c,gi=shapely.get_coordinates(g[keep],return_index=True)
M=np.load(os.path.join(CACHE,'elev_z10.npy')).astype(np.float32); Z,x0,y0=np.load(os.path.join(CACHE,'elev_z10_meta.npy'))
n=2**Z
def elev(lon,lat):
    px=((lon+180)/360*n-x0)*256; r=np.radians(lat); py=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n-y0)*256
    return M[np.clip(py.astype(int),0,M.shape[0]-1),np.clip(px.astype(int),0,M.shape[1]-1)]
mid_lon=(c[1:,0]+c[:-1,0])/2; mid_lat=(c[1:,1]+c[:-1,1])/2
same=gi[1:]==gi[:-1]
R=6371.0088; la=np.radians(c[:,1]); lo=np.radians(c[:,0])
h=np.sin((la[1:]-la[:-1])/2)**2+np.cos(la[1:])*np.cos(la[:-1])*np.sin((lo[1:]-lo[:-1])/2)**2
km=2*R*np.arcsin(np.sqrt(np.clip(h,0,1)))
e=elev(mid_lon,mid_lat)
# lowland and east of Andes (exclude coastal rivers: lon < -79.5 or Pacific side). Use elevation <400m and lon > -79.
nav=same&(e<400)&(mid_lon>-79.2)
print('river km total',km[same].sum().round(),'navigable km',km[nav].sum().round())
key=lambda x,y:(np.round(x*1e5).astype(np.int64)<<32)+np.round(y*1e5).astype(np.int64)
k=key(c[:,0],c[:,1]); uk,inv=np.unique(k,return_inverse=True)
a=inv[:-1][nav]; b=inv[1:][nav]
used=np.unique(np.r_[a,b]); remap=-np.ones(len(uk),int); remap[used]=np.arange(len(used))
pts=np.zeros((len(uk),2)); pts[inv]=c
nmk=np.array(nm,dtype=object)[keep]; named=np.array([bool(x) for x in nmk])[gi[:-1][nav]]
print('named nav km',km[nav][named].sum().round())
np.savez(os.path.join(CACHE,'rivers_graph.npz'),xy=pts[used],a=remap[a],b=remap[b],km=km[nav],named=named)
names=collections.Counter(); 
for i in np.unique(gi[:-1][nav]): pass
print('river nodes',len(used),'edges',len(a))
