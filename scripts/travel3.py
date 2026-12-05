# Travel time v3: roads (Overture/OSM) + lowland rivers + terrain (Mapzen terrarium z10)
import pyarrow.parquet as pq, pyarrow.compute as pc, numpy as np, shapely, json, os, sys, time
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from common import *
SITE=sys.argv[1]; MODE=sys.argv[2] if len(sys.argv)>2 else 'run'
K=float(os.environ.get('K','2.0')); SCALE=float(os.environ.get('SCALE','1.0'))
t0=time.time(); R=6371.0088
# ---------- terrain
M=np.load(os.path.join(CACHE,'elev_z10.npy')).astype(np.float32); Z,x0,y0=np.load(os.path.join(CACHE,'elev_z10_meta.npy')); n2=2**Z
M=np.clip(M,-100,6800)
from scipy.ndimage import uniform_filter
MS=uniform_filter(M,size=3)   # ~450 m smoothing so single noisy pixels don't create cliffs
def pix(lon,lat):
    px=((lon+180)/360*n2-x0)*256; r=np.radians(lat); py=((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*n2-y0)*256
    return np.clip(px.astype(int),1,M.shape[1]-2),np.clip(py.astype(int),1,M.shape[0]-2)
def grad(lon,lat):
    px,py=pix(lon,lat); res=156543.03*np.cos(np.radians(lat))/n2   # m per pixel
    gx=(MS[py,px+1]-MS[py,px-1])/(2*res); gy=(MS[py+1,px]-MS[py-1,px])/(2*res)
    return np.sqrt(gx*gx+gy*gy)
tobler=lambda g:6*np.exp(-3.5*(g+0.05))
# ---------- roads
T=pq.read_table(os.path.join(CACHE,'peru_roads.parquet'),columns=['class','connectors','road_surface','geometry'])
n=T.num_rows
geoms=shapely.from_wkb(T.column('geometry').to_numpy(zero_copy_only=False))
coords,gi=shapely.get_coordinates(geoms,return_index=True)
la=np.radians(coords[:,1]);lo=np.radians(coords[:,0]); same=gi[1:]==gi[:-1]
h=np.sin((la[1:]-la[:-1])/2)**2+np.cos(la[1:])*np.cos(la[:-1])*np.sin((lo[1:]-lo[:-1])/2)**2
L=np.bincount(gi[:-1],weights=2*R*np.arcsin(np.sqrt(np.clip(h,0,1)))*same,minlength=n)
cls=np.array(T.column('class').to_pylist(),dtype=object)
surf=np.array([(r[0]['value'] if r else None) for r in T.column('road_surface').to_pylist()],dtype=object)
PAVED={'paved','paving_stones','metal'}; UNP={'unpaved','dirt','gravel'}
SP={'motorway':(90,50,90),'trunk':(70,40,65),'primary':(60,35,55),'secondary':(50,30,40),'tertiary':(40,25,30),'unclassified':(30,20,25),
    'residential':(25,20,25),'living_street':(15,15,15),'service':(20,15,20),'track':(20,15,15),'unknown':(25,15,20)}
v=np.zeros(n); isroad=np.zeros(n,bool)
for i in range(n):
    c=cls[i]
    if c in SP:
        a_,b_,u_=SP[c]; s=surf[i]; v[i]=a_ if s in PAVED else b_ if s in UNP else u_; isroad[i]=True
con=T.column('connectors').combine_chunks()
off=con.offsets.to_numpy(); ids=pc.struct_field(con.values,'connector_id').to_numpy(zero_copy_only=False); at=pc.struct_field(con.values,'at').to_numpy(zero_copy_only=False)
uid,nid=np.unique(ids,return_inverse=True); NN=len(uid)
segid=np.repeat(np.arange(n),np.diff(off))
k=np.arange(len(ids)-1); ok=segid[k]==segid[k+1]
a=nid[k[ok]]; b=nid[k[ok]+1]; s=segid[k[ok]]; km=np.abs(at[k[ok]+1]-at[k[ok]])*L[s]
xy=shapely.get_coordinates(shapely.line_interpolate_point(geoms[segid],at,normalized=True))
nodexy=np.zeros((NN,2)); nodexy[nid]=xy
mid=(nodexy[a]+nodexy[b])/2; g=grad(mid[:,0],mid[:,1])
vcar=v[s]*SCALE/(1+K*g)
tdrive=np.where(isroad[s],km/np.maximum(vcar,1e-3)*60,km/tobler(np.minimum(g,0.30))*60)
twalk=km/tobler(np.where(isroad[s],np.minimum(g,0.10),np.minimum(g,0.30)))*60
print('graph',NN,len(a),round(time.time()-t0))
def unit(lat,lon):
    la,lo=np.radians(lat),np.radians(lon); return np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
ch2km=lambda d:2*R*np.arcsin(np.clip(d/2,0,1))
tree=cKDTree(unit(nodexy[:,1],nodexy[:,0]))
DET=1.3
def offroad_min(lat,lon,dkm):   # walking off-path from a point to the network
    return dkm*DET/(0.8*tobler(np.minimum(grad(lon,lat),0.35)))*60
if MODE=='calib':
    # (from, to, typical driving hours from route planners)
    TR=[('Lima','Huancayo',-12.046,-77.043,-12.068,-75.210,6.5),('Lima','Trujillo',-12.046,-77.043,-8.112,-79.029,8.5),('Cusco','Puno',-13.517,-71.979,-15.840,-70.022,6.5),
        ('Cusco','Puerto Maldonado',-13.517,-71.979,-12.593,-69.189,9.0),('Arequipa','Puno',-16.409,-71.537,-15.840,-70.022,5.0),('Lima','Huaraz',-12.046,-77.043,-9.527,-77.528,7.5),
        ('Chiclayo','Chachapoyas',-6.771,-79.841,-6.231,-77.869,8.5),('Cajamarca','Trujillo',-7.164,-78.513,-8.112,-79.029,6.0),('Huancayo','Huancavelica',-12.068,-75.210,-12.787,-74.976,3.0),
        ('Cusco','Abancay',-13.517,-71.979,-13.634,-72.881,4.5),('Ayacucho','Lima',-13.163,-74.224,-12.046,-77.043,9.5),('Tarapoto','Yurimaguas',-6.482,-76.373,-5.902,-76.124,2.5)]
    G=coo_matrix((np.r_[tdrive,tdrive]+1e-6,(np.r_[a,b],np.r_[b,a])),shape=(NN,NN)).tocsr()
    errs=[]
    for nm1,nm2,la1,lo1,la2,lo2,hrs in TR:
        _,i1=tree.query(unit(np.array([la1]),np.array([lo1]))); _,i2=tree.query(unit(np.array([la2]),np.array([lo2])))
        d=dijkstra(G,indices=i1[0],limit=60*30)[i2[0]]/60
        errs.append(np.log(d/hrs)); print(f'{nm1}-{nm2}: model {d:.1f} h vs typical {hrs} h')
    print('K',K,'SCALE',SCALE,'mean log ratio',np.mean(errs).round(3),'rmse',np.sqrt(np.mean(np.square(errs))).round(3)); sys.exit()
# ---------- rivers
RG=np.load(os.path.join(CACHE,'rivers_graph.npz')); rxy=RG['xy']; NR=len(rxy)
ra=RG['a']+NN; rb=RG['b']+NN; rt=RG['km']/np.where(RG['named'],12.0,6.0)*60
rd,ri=tree.query(unit(rxy[:,1],rxy[:,0])); rkm=ch2km(rd); link=rkm<1.0
la_=np.arange(NR)[link]+NN; lb_=ri[link]; lt_=offroad_min(rxy[link,1],rxy[link,0],rkm[link])+10
allxy=np.r_[nodexy,rxy]; tree2=cKDTree(unit(allxy[:,1],allxy[:,0]))
C=json.load(open(SITE+'/clinics.json'))['C']; V=json.load(open(SITE+'/ccpp.json'))
clat=np.array(C['lat'])/1e4; clon=np.array(C['lon'])/1e4; f=np.array(C['f'])
lvl=f>>2; pub=(f&2)>0; gen=(f&1)>0
prim=np.where(pub&gen&(lvl>=1))[0]; hosp=np.where(pub&gen&(lvl==2))[0]
vlat=np.array(V['lat'])/1e4; vlon=np.array(V['lon'])/1e4
dv,iv=tree.query(unit(vlat,vlon)); wv=ch2km(dv)
dc,ic=tree.query(unit(clat,clon)); wc=ch2km(dc)
dv2,iv2=tree2.query(unit(vlat,vlon)); wv2=ch2km(dv2)
dc2,ic2=tree2.query(unit(clat,clon)); wc2=ch2km(dc2)
ov=offroad_min(vlat,vlon,wv); ov2=offroad_min(vlat,vlon,wv2); oc=offroad_min(clat,clon,wc); oc2=offroad_min(clat,clon,wc2)
direct_speed=0.8*tobler(np.minimum(grad(vlon,vlat),0.35))
def run(ref,tedge,boat):
    m=len(ref); base=NN+NR if boat else NN; src=base+np.arange(m)
    ic_,oc_,iv_,ov_=(ic2,oc2,iv2,ov2) if boat else (ic,oc,iv,ov)
    ea,eb,et=(np.r_[a,ra,la_],np.r_[b,rb,lb_],np.r_[tedge,rt,lt_]) if boat else (a,b,tedge)
    G=coo_matrix((np.r_[et,et,oc_[ref],oc_[ref]]+1e-6,(np.r_[ea,eb,src,ic_[ref]],np.r_[eb,ea,ic_[ref],src])),shape=(base+m,base+m)).tocsr()
    D,P,S=dijkstra(G,directed=True,indices=src,min_only=True,return_predecessors=True)
    tt=D[iv_]+ov_; who=S[iv_]-base
    ct=cKDTree(unit(clat[ref],clon[ref])); dd,jj=ct.query(unit(vlat,vlon)); tw=ch2km(dd)*DET/direct_speed*60
    use=~np.isfinite(tt)|(tw<tt); return np.where(use,tw,tt),ref[np.where(use,jj,who).astype(int)]
out={}
for nm,ref in (('p',prim),('h',hosp)):
    for md,te,bt in (('car',tdrive,True),('walk',twalk,False),('road',tdrive,False)):
        out[nm+md]=run(ref,te,bt); tt=out[nm+md][0]
        print(nm,md,'median',np.median(tt).round(1),'>60',(tt>60).mean().round(3),'>120',(tt>120).mean().round(3))
cap=lambda arr:[int(min(round(x),65000)) for x in arr]
V['tpc']=cap(out['pcar'][0]);V['cpc']=[int(x) for x in out['pcar'][1]];V['tpw']=cap(out['pwalk'][0]);V['cpw']=[int(x) for x in out['pwalk'][1]]
V['thc']=cap(out['hcar'][0]);V['chc']=[int(x) for x in out['hcar'][1]];V['thw']=cap(out['hwalk'][0]);V['chw']=[int(x) for x in out['hwalk'][1]]
V['off']=[int(round(x*10)) for x in wv]
V['boat']=[int(p<0.9*q)+2*int(h_<0.9*r_) for p,q,h_,r_ in zip(out['pcar'][0],out['proad'][0],out['hcar'][0],out['hroad'][0])]
px,py=pix(vlon,vlat); V['elev']=[int(x) for x in M[py,px]]
json.dump(V,open(SITE+'/ccpp.json','w'),ensure_ascii=False,separators=(',',':'))
print('total',round(time.time()-t0))
