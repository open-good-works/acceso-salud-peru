import pyarrow.parquet as pq, pyarrow.compute as pc, numpy as np, shapely, json, os, sys, time
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
SITE=sys.argv[1]; t0=time.time()
T=pq.read_table(os.path.expanduser('~/ov/peru_roads.parquet'),columns=['class','connectors','road_surface','geometry'])
n=T.num_rows
geoms=shapely.from_wkb(T.column('geometry').to_numpy(zero_copy_only=False))
coords,gi=shapely.get_coordinates(geoms,return_index=True)
R=6371.0088
la=np.radians(coords[:,1]);lo=np.radians(coords[:,0])
same=gi[1:]==gi[:-1]
dlat=la[1:]-la[:-1];dlon=lo[1:]-lo[:-1]
h=np.sin(dlat/2)**2+np.cos(la[1:])*np.cos(la[:-1])*np.sin(dlon/2)**2
seg=2*R*np.arcsin(np.sqrt(np.clip(h,0,1)))*same
L=np.bincount(gi[:-1],weights=seg,minlength=n)   # km per segment
print('lengths',time.time()-t0, L.sum())
cls=np.array(T.column('class').to_pylist(),dtype=object)
# surface: first value
rs=T.column('road_surface').to_pylist()
surf=np.array([ (r[0]['value'] if r else None) for r in rs],dtype=object)
PAVED={'paved','paving_stones','metal'}; UNP={'unpaved','dirt','gravel'}
SP={'motorway':(90,50,90),'trunk':(70,40,65),'primary':(60,35,55),'secondary':(50,30,40),'tertiary':(40,25,30),'unclassified':(30,20,25),
    'residential':(25,20,25),'living_street':(15,15,15),'service':(20,15,20),'track':(20,15,15),'unknown':(25,15,20)}
WALK=3.5
v=np.empty(n)
for i in range(n):
    c=cls[i]
    if c in SP:
        a,b,u=SP[c]; s=surf[i]; v[i]=a if s in PAVED else b if s in UNP else u
    else: v[i]=WALK
print('speeds',time.time()-t0)
# connectors -> edges
con=T.column('connectors').combine_chunks()
off=con.offsets.to_numpy(); ids=pc.struct_field(con.values,'connector_id').to_numpy(zero_copy_only=False); at=pc.struct_field(con.values,'at').to_numpy(zero_copy_only=False)
uid,nid=np.unique(ids,return_inverse=True); NN=len(uid)
segid=np.repeat(np.arange(n),np.diff(off))
# consecutive pairs within same segment (assumes sorted by at)
k=np.arange(len(ids)-1); ok=segid[k]==segid[k+1]
a=nid[k[ok]]; b=nid[k[ok]+1]; s=segid[k[ok]]; frac=np.abs(at[k[ok]+1]-at[k[ok]])
km=frac*L[s]; tdrive=km/v[s]*60; twalk=km/WALK*60   # minutes
print('nodes',NN,'edges',len(a),time.time()-t0)
# node coords: position of connector along geometry ~ use at=0 / at=1 endpoints approx -> compute via shapely line_interpolate_point normalized
pts=shapely.line_interpolate_point(geoms[segid],at,normalized=True)
xy=shapely.get_coordinates(pts)
nodexy=np.zeros((NN,2)); nodexy[nid]=xy
print('node xy',time.time()-t0)
RG=np.load(os.path.expanduser('~/ov/rivers_graph.npz')); rxy=RG['xy']; NR=len(rxy)
ra=RG['a']+NN; rb=RG['b']+NN; rt=RG['km']/np.where(RG['named'],12.0,6.0)*60
print('river nodes',NR)
def unit(lat,lon):
    la,lo=np.radians(lat),np.radians(lon); return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
DET=1.3
ch2km=lambda d:2*R*np.arcsin(np.clip(d/2,0,1))
tree=cKDTree(unit(nodexy[:,1],nodexy[:,0]))
rtree_d,rtree_i=tree.query(unit(rxy[:,1],rxy[:,0]))
rkm=ch2km(rtree_d); link=rkm<1.0
la_=np.arange(NR)[link]+NN; lb_=rtree_i[link]; lt_=rkm[link]*DET/4*60+10   # walk + 10 min to board
print('river-road links',link.sum())
allxy=np.r_[nodexy,rxy]; tree2=cKDTree(unit(allxy[:,1],allxy[:,0]))
C=json.load(open(SITE+'/clinics.json'))['C']; V=json.load(open(SITE+'/ccpp.json'))
clat=np.array(C['lat'])/1e4; clon=np.array(C['lon'])/1e4; f=np.array(C['f'])
lvl=f>>2; pub=(f&2)>0; gen=(f&1)>0
prim=np.where(pub&gen&(lvl>=1))[0]; hosp=np.where((lvl==2)&gen)[0]
vlat=np.array(V['lat'])/1e4; vlon=np.array(V['lon'])/1e4
dv,iv=tree.query(unit(vlat,vlon)); wv=ch2km(dv)*DET
dc,ic=tree.query(unit(clat,clon)); wc=ch2km(dc)*DET
dv2,iv2=tree2.query(unit(vlat,vlon)); wv2=ch2km(dv2)*DET
dc2,ic2=tree2.query(unit(clat,clon)); wc2=ch2km(dc2)*DET
def run(ref,tedge,name,boat=False):
    m=len(ref); base=NN+NR if boat else NN; src=base+np.arange(m)
    ic_,wc_,iv_,wv_=(ic2,wc2,iv2,wv2) if boat else (ic,wc,iv,wv)
    ea,eb,et=(np.r_[a,ra,la_],np.r_[b,rb,lb_],np.r_[tedge,rt,lt_]) if boat else (a,b,tedge)
    rows=np.r_[ea,eb,src,ic_[ref]]; cols=np.r_[eb,ea,ic_[ref],src]
    w=np.r_[et,et,wc_[ref]/4*60,wc_[ref]/4*60]+1e-6
    G=coo_matrix((w,(rows,cols)),shape=(base+m,base+m)).tocsr()
    t1=time.time(); D,P,S=dijkstra(G,directed=True,indices=src,min_only=True,return_predecessors=True)
    print(name,'dijkstra',round(time.time()-t1),'s')
    tt=D[iv_]+wv_/4*60; who=S[iv_]-base
    # direct walking option (straight line village->clinic * detour)
    ctree=cKDTree(unit(clat[ref],clon[ref])); dd,jj=ctree.query(unit(vlat,vlon)); tw=ch2km(dd)*DET/4*60
    use=~np.isfinite(tt)|(tw<tt); tt=np.where(use,tw,tt); who=np.where(use,jj,who)
    return tt,ref[who.astype(int)]
out={}
for name,ref in (('p',prim),('h',hosp)):
    for mode,te,boat in (('car',tdrive,True),('walk',twalk,False),('road',tdrive,False)):
        tt,who=run(ref,te,name+mode,boat)
        out[name+mode]=(tt,who)
        print(name,mode,'median min',np.median(tt).round(1),'>60',(tt>60).mean().round(3),'>120',(tt>120).mean().round(3),'>240',(tt>240).mean().round(3))
V['tpc']=[int(min(round(x),65000)) for x in out['pcar'][0]]; V['cpc']=[int(x) for x in out['pcar'][1]]
V['tpw']=[int(min(round(x),65000)) for x in out['pwalk'][0]]; V['cpw']=[int(x) for x in out['pwalk'][1]]
V['thc']=[int(min(round(x),65000)) for x in out['hcar'][0]]; V['chc']=[int(x) for x in out['hcar'][1]]
V['thw']=[int(min(round(x),65000)) for x in out['hwalk'][0]]; V['chw']=[int(x) for x in out['hwalk'][1]]
V['off']=[int(round(x*10)) for x in wv]   # km to nearest road x10
V['boat']=[int(p<0.9*q)+2*int(h<0.9*r) for p,q,h,r in zip(out['pcar'][0],out['proad'][0],out['hcar'][0],out['hroad'][0])]
print('boat helps posta',np.mean([b&1 for b in V['boat']]),'hosp',np.mean([b>>1 for b in V['boat']]))
json.dump(V,open(SITE+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
print('total',time.time()-t0)
